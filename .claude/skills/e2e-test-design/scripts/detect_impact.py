#!/usr/bin/env python3
"""Run 3-level impact detection on test cases based on changed files.

Detects which test cases are impacted by code changes using:
  Level 1: Direct file matching (source_files in frontmatter)
  Level 2: Transitive dependency lookup (via _dependency-graph.yaml)
  Level 3: Behavioral change classification (via _fingerprints.yaml)

Usage:
    # With explicit changed files
    python detect_impact.py --test-cases-dir test-cases/ --changed-files src/auth/login.ts src/models/User.ts

    # With git diff reference
    python detect_impact.py --test-cases-dir test-cases/ --git-diff HEAD~1

    # Output to file instead of stdout
    python detect_impact.py --test-cases-dir test-cases/ --git-diff HEAD~3 --output report.yaml

    # With source root for re-parsing (Level 3)
    python detect_impact.py --test-cases-dir test-cases/ --git-diff HEAD~1 --source-root src/
"""

import argparse
import os
import subprocess
import sys
from collections import defaultdict

# Add script directory to path so tc_utils can be imported when running directly
# (e.g. python scripts/detect_impact.py). __init__.py also exists for package imports.
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from tc_utils import (
    detect_language,
    dump_yaml_string,
    extract_functions,
    find_test_case_files,
    load_yaml,
    parse_frontmatter,
    write_yaml,
)

# Import max_impact here to avoid circular reference — it's defined below
# but we need it in merge_wiki_impacts too


# --- Staleness detection ---


def _get_git_commit_date(ref):
    """Get the commit date for a git ref as YYYY-MM-DD string."""
    try:
        result = subprocess.run(
            ["git", "log", "-1", "--format=%ci", ref],
            capture_output=True, text=True, check=True,
        )
        # Output format: "2025-06-15 14:30:00 +0700" → extract date part
        date_str = result.stdout.strip().split(" ")[0]
        return date_str
    except (subprocess.CalledProcessError, FileNotFoundError, IndexError):
        return None


def check_metadata_staleness(dep_graph, fingerprints, git_ref):
    """Warn if metadata generated_at is older than the git ref commit date.

    Prints warnings to stderr. Does not block execution.
    Only runs when git_ref is provided (--git-diff mode).
    """
    if not git_ref:
        return

    commit_date = _get_git_commit_date(git_ref)
    if not commit_date:
        return

    for label, data in [
        ("_dependency-graph.yaml", dep_graph),
        ("_fingerprints.yaml", fingerprints),
    ]:
        if not data:
            continue
        generated_at = data.get("generated_at", "")
        if not generated_at:
            continue
        # Compare date strings (YYYY-MM-DD format is lexicographically sortable)
        gen_date = str(generated_at).strip().strip('"')
        if gen_date < commit_date:
            print(
                f"WARNING: {label} is stale (generated: {gen_date}, "
                f"comparing against commit from: {commit_date}). "
                f"Consider regenerating with generate_metadata.py.",
                file=sys.stderr,
            )


# --- Impact levels ---
IMPACT_NONE = "none"
IMPACT_LOW = "low"
IMPACT_MEDIUM = "medium"
IMPACT_HIGH = "high"

IMPACT_ORDER = {IMPACT_NONE: 0, IMPACT_LOW: 1, IMPACT_MEDIUM: 2, IMPACT_HIGH: 3}


def max_impact(a, b):
    return a if IMPACT_ORDER.get(a, 0) >= IMPACT_ORDER.get(b, 0) else b


# --- Get changed files ---


def get_changed_files_from_git(ref):
    """Run git diff --name-only against the given ref."""
    try:
        result = subprocess.run(
            ["git", "diff", "--name-only", ref],
            capture_output=True, text=True, check=True,
        )
        files = [f.strip() for f in result.stdout.strip().split("\n") if f.strip()]
        return files
    except (subprocess.CalledProcessError, FileNotFoundError) as e:
        print(f"Error running git diff: {e}", file=sys.stderr)
        return []


# --- Parse test cases ---


def load_test_cases(test_cases_dir):
    """Load all test case .md files and parse their frontmatter.

    Returns list of dicts with keys: file, meta, source_files, source_functions, dependencies.
    """
    test_cases = []
    for md_path in find_test_case_files(test_cases_dir):
        meta, _ = parse_frontmatter(md_path)
        if meta is None:
            continue

        tc_id = meta.get("id", os.path.basename(md_path))
        source_files = meta.get("source_files", [])
        source_functions = meta.get("source_functions", [])
        dependencies = meta.get("dependencies", [])

        test_cases.append({
            "id": tc_id,
            "file": os.path.relpath(md_path, test_cases_dir) if test_cases_dir else md_path,
            "meta": meta,
            "source_files": source_files if isinstance(source_files, list) else [],
            "source_functions": source_functions if isinstance(source_functions, list) else [],
            "dependencies": dependencies if isinstance(dependencies, list) else [],
        })

    return test_cases


# --- Level 1: Direct Impact ---


def detect_level1(test_cases, changed_files):
    """Find test cases that directly reference changed files.

    Returns dict: tc_id -> {test_case, changed_files, match_type}
    """
    impacts = {}
    changed_set = set(changed_files)

    for tc in test_cases:
        matched_files = []

        # Match against source_files
        for sf in tc["source_files"]:
            if sf in changed_set:
                matched_files.append(sf)

        # Match against source_functions[].file
        for sfn in tc["source_functions"]:
            fn_file = sfn.get("file", "")
            if fn_file in changed_set and fn_file not in matched_files:
                matched_files.append(fn_file)

        if matched_files:
            impacts[tc["id"]] = {
                "test_case": tc,
                "changed_files": matched_files,
                "detection_level": 1,
                "match_type": "direct",
            }

    return impacts


# --- Level 2: Transitive Impact ---


def detect_level2(test_cases, changed_files, dep_graph, level1_ids):
    """Find test cases affected through import chains (max 2 hops).

    Args:
        dep_graph: Loaded _dependency-graph.yaml data.
        level1_ids: Set of tc IDs already found by Level 1 (to avoid duplicates).
    """
    impacts = {}

    if not dep_graph or "files" not in dep_graph:
        return impacts

    graph_files = dep_graph["files"]

    for changed_file in changed_files:
        # Hop 1: files that directly import the changed file
        hop1_files = []
        file_data = graph_files.get(changed_file)
        if file_data and "imported_by" in file_data:
            hop1_files = file_data["imported_by"]

        # Hop 2: files that import hop1 files
        hop2_files = []
        for h1 in hop1_files:
            h1_data = graph_files.get(h1)
            if h1_data and "imported_by" in h1_data:
                for h2 in h1_data["imported_by"]:
                    if h2 not in hop1_files and h2 != changed_file:
                        hop2_files.append(h2)

        all_affected = set(hop1_files) | set(hop2_files)

        for tc in test_cases:
            if tc["id"] in level1_ids or tc["id"] in impacts:
                continue

            # Check if any affected file is in this test case's source_files or dependencies
            tc_files = set(tc["source_files"]) | set(tc["dependencies"])
            matched = tc_files & all_affected

            if matched:
                # Pick the via_file with fewest hops; break ties alphabetically
                hop1_matched = sorted(m for m in matched if m in hop1_files)
                hop2_matched = sorted(m for m in matched if m not in hop1_files)
                if hop1_matched:
                    via_file = hop1_matched[0]
                    hops = 1
                else:
                    via_file = hop2_matched[0]
                    hops = 2
                impacts[tc["id"]] = {
                    "test_case": tc,
                    "changed_files": [changed_file],
                    "detection_level": 2,
                    "match_type": "transitive",
                    "via_file": via_file,
                    "hops": hops,
                    "all_via_files": sorted(matched),
                }

    return impacts


# --- Level 3: Behavioral Classification ---


def detect_level3(all_impacts, fingerprints, source_root=None):
    """Classify each impacted test case by comparing function fingerprints.

    Modifies impacts in-place, adding impact_level and reason.
    """
    has_fingerprints = fingerprints and "files" in fingerprints
    fp_files = fingerprints.get("files", {}) if has_fingerprints else {}

    for tc_id, impact in all_impacts.items():
        tc = impact["test_case"]
        impact_level = IMPACT_NONE
        reason = ""

        source_functions = tc.get("source_functions", [])

        if source_functions and has_fingerprints:
            for sfn in source_functions:
                fn_file = sfn.get("file", "")
                fn_name = sfn.get("function", "")

                if not fn_file or not fn_name:
                    continue

                # Get old fingerprint
                old_fp = None
                if fn_file in fp_files:
                    file_funcs = fp_files[fn_file].get("functions", {})
                    old_fp = file_funcs.get(fn_name)

                if not old_fp:
                    impact_level = max_impact(impact_level, IMPACT_MEDIUM)
                    reason = reason or f"No previous fingerprint for {fn_name} in {fn_file}"
                    continue

                # Get current fingerprint (re-parse source file if available)
                new_fp = _get_current_fingerprint(fn_file, fn_name, source_root)

                if new_fp is None:
                    # Can't re-parse — use signature_hash from test case frontmatter
                    tc_sig_hash = sfn.get("signature_hash", "")
                    old_sig_hash = old_fp.get("signature_hash", "")
                    if tc_sig_hash and old_sig_hash and tc_sig_hash != old_sig_hash:
                        impact_level = max_impact(impact_level, IMPACT_HIGH)
                        reason = f"Function signature changed: {fn_name}"
                    else:
                        impact_level = max_impact(impact_level, IMPACT_MEDIUM)
                        reason = reason or f"Cannot re-parse {fn_file}, defaulting to MEDIUM"
                    continue

                # Compare fingerprints
                if old_fp.get("signature_hash") != new_fp.get("signature_hash"):
                    impact_level = max_impact(impact_level, IMPACT_HIGH)
                    reason = f"Function signature changed: {fn_name}"
                elif old_fp.get("body_hash") != new_fp.get("body_hash"):
                    impact_level = max_impact(impact_level, IMPACT_MEDIUM)
                    reason = reason or f"Function body changed: {fn_name}"
                # else: no change for this function

        elif not source_functions:
            # Legacy test case — no function-level data
            if impact["detection_level"] == 1:
                impact_level = IMPACT_MEDIUM
                reason = "File changed, no function-level data (legacy test case)"
            else:
                impact_level = IMPACT_LOW
                reason = "Transitive dependency changed, no function-level data"
        elif not has_fingerprints:
            impact_level = IMPACT_MEDIUM
            reason = "No fingerprints available, manual review needed"

        # Default for transitive-only matches
        if impact["detection_level"] == 2 and impact_level == IMPACT_NONE:
            hops = impact.get("hops", 1)
            via = impact.get("via_file", "unknown")
            impact_level = IMPACT_LOW
            reason = f"Transitive dependency changed: {impact['changed_files'][0]} ({hops} hop via {via})"

        # If still NONE after all checks (direct match but no behavioral change)
        if impact_level == IMPACT_NONE and impact["detection_level"] == 1:
            reason = reason or "No behavioral change detected"

        impact["impact_level"] = impact_level
        impact["reason"] = reason


def _get_current_fingerprint(fn_file, fn_name, source_root):
    """Re-parse a source file to get current function fingerprint."""
    if not source_root:
        return None

    # Try to find the file
    full_path = os.path.join(source_root, fn_file)
    if not os.path.isfile(full_path):
        # Try without source_root prefix in fn_file
        basename = fn_file.split("/", 1)[-1] if "/" in fn_file else fn_file
        full_path = os.path.join(source_root, basename)
        if not os.path.isfile(full_path):
            return None

    language = detect_language(full_path)
    if not language:
        return None

    try:
        with open(full_path, "r", encoding="utf-8", errors="replace") as f:
            source_text = f.read()
    except (OSError, IOError):
        return None

    functions = extract_functions(source_text, language, filepath=full_path)
    for func in functions:
        if func["name"] == fn_name:
            return {
                "signature_hash": func["signature_hash"],
                "body_hash": func["body_hash"],
            }

    return None


# --- Wiki impact merging ---


def merge_wiki_impacts(all_impacts, wiki_report):
    """Merge wiki change impacts into code change impacts.

    For test cases that appear in both code and wiki impacts, take the
    maximum impact level. For test cases only in wiki impact, add them.

    Args:
        all_impacts: dict of tc_id -> impact (from code detection), modified in-place
        wiki_report: Loaded wiki impact report YAML (from wiki_diff.py)

    Returns:
        list of wiki-only impacted TC IDs (newly added)
    """
    if not wiki_report:
        return []

    page_results = wiki_report.get("page_results", [])
    wiki_only_ids = []

    for page_result in page_results:
        wiki_impact_level = page_result.get("impact_level", "none")
        if wiki_impact_level == "none":
            continue

        wiki_reason = page_result.get("reason", "Wiki content changed")
        page_id = page_result.get("page_id", "")
        page_title = page_result.get("title", "")
        linked_tcs = page_result.get("linked_test_cases", [])

        for tc_id in linked_tcs:
            if tc_id in all_impacts:
                # Merge: take max impact level
                existing_level = all_impacts[tc_id].get("impact_level", IMPACT_NONE)
                merged_level = max_impact(existing_level, wiki_impact_level)
                if IMPACT_ORDER.get(wiki_impact_level, 0) > IMPACT_ORDER.get(existing_level, 0):
                    all_impacts[tc_id]["impact_level"] = merged_level
                    all_impacts[tc_id]["reason"] = f"Wiki: {wiki_reason} (page {page_id}: {page_title})"
                all_impacts[tc_id]["wiki_change"] = {
                    "page_id": page_id,
                    "title": page_title,
                    "impact_level": wiki_impact_level,
                    "reason": wiki_reason,
                }
            else:
                # Wiki-only impact — create new entry
                all_impacts[tc_id] = {
                    "test_case": {"id": tc_id, "file": "", "meta": {}, "source_files": [], "source_functions": [], "dependencies": []},
                    "changed_files": [],
                    "detection_level": 0,
                    "match_type": "wiki",
                    "impact_level": wiki_impact_level,
                    "reason": f"Wiki: {wiki_reason} (page {page_id}: {page_title})",
                    "wiki_change": {
                        "page_id": page_id,
                        "title": page_title,
                        "impact_level": wiki_impact_level,
                        "reason": wiki_reason,
                    },
                }
                wiki_only_ids.append(tc_id)

    return wiki_only_ids


# --- Build report ---


def build_report(all_impacts, changed_files):
    """Build the final YAML report structure."""
    # Count by impact level
    by_impact = defaultdict(int)
    for impact in all_impacts.values():
        level = impact.get("impact_level", IMPACT_MEDIUM)
        by_impact[level] += 1

    # Sort by impact level (HIGH first)
    sorted_impacts = sorted(
        all_impacts.values(),
        key=lambda x: -IMPACT_ORDER.get(x.get("impact_level", IMPACT_MEDIUM), 0),
    )

    impacted_list = []
    for impact in sorted_impacts:
        tc = impact["test_case"]
        entry = {
            "test_case": tc["id"],
            "file": tc["file"],
            "impact_level": impact.get("impact_level", IMPACT_MEDIUM),
            "reason": impact.get("reason", ""),
            "detection_level": impact.get("detection_level", 1),
            "changed_files": impact.get("changed_files", []),
        }
        if impact.get("via_file"):
            entry["via_file"] = impact["via_file"]
        if impact.get("hops"):
            entry["hops"] = impact["hops"]
        if impact.get("wiki_change"):
            entry["wiki_change"] = impact["wiki_change"]
        impacted_list.append(entry)

    report = {
        "detection_summary": {
            "total_changed_files": len(changed_files),
            "total_impacted_test_cases": len(all_impacts),
            "by_impact": dict(by_impact),
        },
        "impacted_test_cases": impacted_list,
    }

    return report


# --- Main ---


def main():
    parser = argparse.ArgumentParser(
        description="Run 3-level impact detection on test cases."
    )
    parser.add_argument(
        "--test-cases-dir",
        required=True,
        help="Directory containing test case .md files",
    )
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument(
        "--changed-files",
        nargs="+",
        help="List of changed source files",
    )
    group.add_argument(
        "--git-diff",
        help="Git ref to diff against (e.g., HEAD~1, main)",
    )
    parser.add_argument(
        "--source-root",
        default=None,
        help="Source root directory for re-parsing files (enables full Level 3)",
    )
    parser.add_argument(
        "--output",
        default=None,
        help="Output file path (default: stdout)",
    )
    parser.add_argument(
        "--wiki-changes",
        default=None,
        help="Path to wiki impact report YAML (from wiki_diff.py). Merges wiki impacts into code impacts.",
    )

    args = parser.parse_args()

    test_cases_dir = args.test_cases_dir

    # Get changed files
    if args.changed_files:
        changed_files = args.changed_files
    else:
        changed_files = get_changed_files_from_git(args.git_diff)

    if not changed_files:
        print("No changed files detected.", file=sys.stderr)
        report = {
            "detection_summary": {
                "total_changed_files": 0,
                "total_impacted_test_cases": 0,
                "by_impact": {},
            },
            "impacted_test_cases": [],
        }
        _output_report(report, args.output)
        return

    print(f"Changed files ({len(changed_files)}):", file=sys.stderr)
    for f in changed_files:
        print(f"  - {f}", file=sys.stderr)

    # Load test cases
    test_cases = load_test_cases(test_cases_dir)
    if not test_cases:
        print(f"No test cases found in {test_cases_dir}", file=sys.stderr)
        report = {
            "detection_summary": {
                "total_changed_files": len(changed_files),
                "total_impacted_test_cases": 0,
                "by_impact": {},
            },
            "impacted_test_cases": [],
        }
        _output_report(report, args.output)
        return

    print(f"Loaded {len(test_cases)} test cases", file=sys.stderr)

    # Load metadata files
    dep_graph_path = os.path.join(test_cases_dir, "_dependency-graph.yaml")
    dep_graph = load_yaml(dep_graph_path)
    fp_path = os.path.join(test_cases_dir, "_fingerprints.yaml")
    fingerprints = load_yaml(fp_path)

    # Staleness check — warn if metadata is older than the git ref
    git_ref = args.git_diff if args.git_diff else None
    check_metadata_staleness(dep_graph, fingerprints, git_ref)

    # Level 1: Direct impact
    print("Running Level 1 (Direct) detection...", file=sys.stderr)
    level1 = detect_level1(test_cases, changed_files)
    print(f"  Level 1: {len(level1)} directly impacted", file=sys.stderr)

    # Level 2: Transitive impact
    if dep_graph:
        print("Running Level 2 (Transitive) detection...", file=sys.stderr)
        level2 = detect_level2(test_cases, changed_files, dep_graph, set(level1.keys()))
        print(f"  Level 2: {len(level2)} transitively impacted", file=sys.stderr)
    else:
        print(
            "  Skipping Level 2: no _dependency-graph.yaml found",
            file=sys.stderr,
        )
        level2 = {}

    # Merge all impacts
    all_impacts = {}
    all_impacts.update(level1)
    all_impacts.update(level2)

    # Level 3: Behavioral classification

    if fingerprints:
        print("Running Level 3 (Behavioral) classification...", file=sys.stderr)
    else:
        print(
            "  Level 3 degraded: no _fingerprints.yaml, defaulting to MEDIUM",
            file=sys.stderr,
        )

    detect_level3(all_impacts, fingerprints, source_root=args.source_root)

    # Merge wiki impacts if provided
    if args.wiki_changes:
        wiki_report = load_yaml(args.wiki_changes)
        if wiki_report:
            print("Merging wiki change impacts...", file=sys.stderr)
            wiki_only = merge_wiki_impacts(all_impacts, wiki_report)
            if wiki_only:
                print(f"  Wiki-only impacts: {len(wiki_only)} test cases", file=sys.stderr)
        else:
            print(f"  Warning: Could not load wiki report from {args.wiki_changes}", file=sys.stderr)

    # Build and output report
    report = build_report(all_impacts, changed_files)

    summary = report["detection_summary"]
    print(
        f"\nSummary: {summary['total_impacted_test_cases']} impacted test cases "
        f"({summary.get('by_impact', {})})",
        file=sys.stderr,
    )

    _output_report(report, args.output)


def _output_report(report, output_path):
    """Write report to file or stdout."""
    if output_path:
        write_yaml(output_path, report)
        print(f"Report written to {output_path}", file=sys.stderr)
    else:
        print(dump_yaml_string(report))


if __name__ == "__main__":
    main()
