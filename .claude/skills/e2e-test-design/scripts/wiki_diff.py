#!/usr/bin/env python3
"""Compare cached wiki versions vs current versions, detect impacted test cases.

Loads cached wiki content, fetches current version from Confluence,
computes structured diffs, and classifies change impact on linked test cases.

Requires: requests>=2.31.0, beautifulsoup4>=4.12.0, PyYAML>=6.0

Usage (Cloud — email + API token):
    python scripts/wiki_diff.py \
      --base-url https://domain.atlassian.net \
      --page-ids 12345 \
      --auth-email user@domain.com \
      --auth-token API_TOKEN \
      --test-cases-dir test-cases/ \
      --output wiki-impact-report.yaml

Usage (Data Center/Server — Personal Access Token):
    python scripts/wiki_diff.py \
      --base-url https://confluence.company.com \
      --page-ids 12345 \
      --auth-pat YOUR_PERSONAL_ACCESS_TOKEN \
      --test-cases-dir test-cases/ \
      --output wiki-impact-report.yaml
"""

import argparse
import difflib
import os
import re
import sys
from collections import defaultdict

import yaml

# Add script directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from tc_utils import dump_yaml_string, find_test_case_files, parse_frontmatter, write_yaml
from wiki_fetcher import (
    cache_page,
    convert_storage_to_markdown,
    fetch_page,
    make_auth_header,
    make_pat_header,
)


# --- Cache loading ---


def load_cached_version(cache_dir, page_id):
    """Load the latest cached version for a page.

    Args:
        cache_dir: Base wiki cache directory (e.g., test-cases/_wiki-cache)
        page_id: Confluence page ID

    Returns:
        dict with keys: version, html_content, md_content, meta
        or None if no cache exists.
    """
    page_cache_dir = os.path.join(cache_dir, str(page_id))
    meta_path = os.path.join(page_cache_dir, "meta.yaml")

    if not os.path.isfile(meta_path):
        return None

    with open(meta_path, "r", encoding="utf-8") as f:
        meta = yaml.safe_load(f.read())

    if not meta:
        return None

    latest_version = meta.get("latest_version", 0)
    if latest_version == 0:
        return None

    # Load cached content
    html_path = os.path.join(page_cache_dir, f"v{latest_version}.html")
    md_path = os.path.join(page_cache_dir, f"v{latest_version}.md")

    html_content = ""
    md_content = ""

    if os.path.isfile(html_path):
        with open(html_path, "r", encoding="utf-8") as f:
            html_content = f.read()

    if os.path.isfile(md_path):
        with open(md_path, "r", encoding="utf-8") as f:
            md_content = f.read()

    return {
        "version": latest_version,
        "html_content": html_content,
        "md_content": md_content,
        "meta": meta,
    }


# --- Diff computation ---


def diff_versions(old_content, new_content):
    """Compute a structured diff between two versions of content.

    Uses Markdown content for readable diffs. Splits by sections (## headings)
    to provide section-level granularity.

    Args:
        old_content: Previous version Markdown string
        new_content: Current version Markdown string

    Returns:
        dict with keys:
            has_changes: bool
            sections_added: list of section titles
            sections_removed: list of section titles
            sections_modified: list of section titles
            sections_unchanged: list of section titles
            unified_diff: string (unified diff format)
            change_ratio: float (0.0 = identical, 1.0 = completely different)
    """
    if old_content == new_content:
        return {
            "has_changes": False,
            "sections_added": [],
            "sections_removed": [],
            "sections_modified": [],
            "sections_unchanged": _extract_sections(new_content),
            "unified_diff": "",
            "change_ratio": 0.0,
        }

    old_sections = _parse_sections(old_content)
    new_sections = _parse_sections(new_content)

    old_titles = set(old_sections.keys())
    new_titles = set(new_sections.keys())

    added = sorted(new_titles - old_titles)
    removed = sorted(old_titles - new_titles)
    common = old_titles & new_titles

    modified = []
    unchanged = []
    for title in sorted(common):
        if old_sections[title] != new_sections[title]:
            modified.append(title)
        else:
            unchanged.append(title)

    # Compute unified diff
    old_lines = old_content.splitlines(keepends=True)
    new_lines = new_content.splitlines(keepends=True)
    unified = "".join(difflib.unified_diff(
        old_lines, new_lines,
        fromfile="cached", tofile="current",
        lineterm="",
    ))

    # Compute change ratio using SequenceMatcher
    matcher = difflib.SequenceMatcher(None, old_content, new_content)
    change_ratio = round(1.0 - matcher.ratio(), 3)

    return {
        "has_changes": True,
        "sections_added": added,
        "sections_removed": removed,
        "sections_modified": modified,
        "sections_unchanged": unchanged,
        "unified_diff": unified,
        "change_ratio": change_ratio,
    }


def _extract_sections(content):
    """Extract section titles from Markdown content."""
    titles = []
    for line in content.split("\n"):
        stripped = line.strip()
        if stripped.startswith("#"):
            # Remove # prefix and strip
            title = stripped.lstrip("#").strip()
            if title:
                titles.append(title)
    return titles


def _parse_sections(content):
    """Parse Markdown content into sections by heading.

    Returns:
        dict: {section_title: section_content}
    """
    sections = {}
    current_title = "(intro)"
    current_lines = []

    for line in content.split("\n"):
        stripped = line.strip()
        if stripped.startswith("#"):
            # Save previous section
            if current_lines or current_title != "(intro)":
                sections[current_title] = "\n".join(current_lines)
            current_title = stripped.lstrip("#").strip()
            current_lines = []
        else:
            current_lines.append(line)

    # Save last section
    if current_lines or current_title != "(intro)":
        sections[current_title] = "\n".join(current_lines)

    return sections


# --- Impact classification ---


def classify_wiki_change_impact(diff_result):
    """Classify the impact level of wiki changes on test cases.

    Args:
        diff_result: Output from diff_versions()

    Returns:
        dict with keys: impact_level, reason
    """
    if not diff_result["has_changes"]:
        return {"impact_level": "none", "reason": "No changes detected"}

    removed = diff_result["sections_removed"]
    modified = diff_result["sections_modified"]
    added = diff_result["sections_added"]
    ratio = diff_result["change_ratio"]

    # HIGH: sections removed or heavily modified (>30% change)
    if removed:
        return {
            "impact_level": "high",
            "reason": f"Sections removed: {', '.join(removed)}",
        }

    if ratio > 0.3:
        return {
            "impact_level": "high",
            "reason": f"Major content change ({ratio:.0%} different)",
        }

    # MEDIUM: sections modified
    if modified:
        return {
            "impact_level": "medium",
            "reason": f"Sections modified: {', '.join(modified)}",
        }

    # LOW: only additions (new content, existing unchanged)
    if added and not modified and not removed:
        return {
            "impact_level": "low",
            "reason": f"Sections added: {', '.join(added)}",
        }

    # Fallback
    return {
        "impact_level": "medium",
        "reason": f"Content changed ({ratio:.0%} different)",
    }


# --- Full detection workflow ---


def detect_wiki_impact(base_url, page_ids, headers, cache_dir, test_cases_dir):
    """Full workflow: load cache, fetch current, diff, find linked TCs, classify.

    Args:
        base_url: Confluence base URL
        page_ids: List of page IDs to check
        headers: Auth headers
        cache_dir: Wiki cache directory (e.g., test-cases/_wiki-cache)
        test_cases_dir: Test cases directory

    Returns:
        dict: impact report with per-page results
    """
    results = []

    for page_id in page_ids:
        page_id_str = str(page_id)
        print(f"\n--- Checking page {page_id_str} ---", file=sys.stderr)

        # Load cached version
        cached = load_cached_version(cache_dir, page_id_str)
        if not cached:
            print(f"  No cache found for page {page_id_str}, fetching fresh...", file=sys.stderr)

        # Fetch current version
        current_data = fetch_page(base_url, page_id_str, headers)
        if not current_data:
            print(f"  SKIPPED: Could not fetch page {page_id_str}", file=sys.stderr)
            continue

        current_version = current_data.get("version", {}).get("number", 0)
        title = current_data.get("title", "")

        # Check if version has changed
        if cached and cached["version"] == current_version:
            print(f"  No version change (v{current_version})", file=sys.stderr)
            results.append({
                "page_id": page_id_str,
                "title": title,
                "cached_version": cached["version"],
                "current_version": current_version,
                "impact_level": "none",
                "reason": "Same version",
                "linked_test_cases": [],
            })
            continue

        # Convert current content to Markdown
        storage_html = current_data.get("body", {}).get("storage", {}).get("value", "")
        current_md = convert_storage_to_markdown(storage_html)

        # Compute diff
        old_md = cached["md_content"] if cached else ""
        diff_result = diff_versions(old_md, current_md)

        # Classify impact
        classification = classify_wiki_change_impact(diff_result)

        # Find linked test cases
        linked_tcs = _find_linked_test_cases(test_cases_dir, page_id_str)

        # Cache the new version
        cache_page(current_data, current_md, cache_dir)

        result = {
            "page_id": page_id_str,
            "title": title,
            "cached_version": cached["version"] if cached else None,
            "current_version": current_version,
            "impact_level": classification["impact_level"],
            "reason": classification["reason"],
            "change_ratio": diff_result.get("change_ratio", 0),
            "sections_added": diff_result.get("sections_added", []),
            "sections_removed": diff_result.get("sections_removed", []),
            "sections_modified": diff_result.get("sections_modified", []),
            "linked_test_cases": [tc["id"] for tc in linked_tcs],
        }
        results.append(result)

        print(
            f"  v{cached['version'] if cached else '?'} → v{current_version}: "
            f"{classification['impact_level'].upper()} — {classification['reason']}",
            file=sys.stderr,
        )
        if linked_tcs:
            print(f"  Linked TCs: {', '.join(tc['id'] for tc in linked_tcs)}", file=sys.stderr)

    # Build report
    by_impact = defaultdict(int)
    all_linked = []
    for r in results:
        by_impact[r["impact_level"]] += 1
        all_linked.extend(r.get("linked_test_cases", []))

    report = {
        "wiki_impact_summary": {
            "total_pages_checked": len(page_ids),
            "pages_with_changes": sum(1 for r in results if r["impact_level"] != "none"),
            "total_linked_test_cases": len(set(all_linked)),
            "by_impact": dict(by_impact),
        },
        "page_results": results,
    }

    return report


def _find_linked_test_cases(test_cases_dir, page_id):
    """Find test cases that reference a specific wiki page ID.

    Searches wiki_sources in test case frontmatter.
    """
    linked = []
    for md_path in find_test_case_files(test_cases_dir):
        meta, _ = parse_frontmatter(md_path)
        if not meta:
            continue

        wiki_sources = meta.get("wiki_sources", [])
        if not isinstance(wiki_sources, list):
            continue

        for ws in wiki_sources:
            if str(ws.get("page_id", "")) == str(page_id):
                linked.append({
                    "id": meta.get("id", os.path.basename(md_path)),
                    "file": md_path,
                })
                break

    return linked


# --- CLI ---


def main():
    parser = argparse.ArgumentParser(
        description="Compare cached wiki versions vs current, detect impacted test cases."
    )
    parser.add_argument(
        "--base-url",
        required=True,
        help="Confluence base URL (e.g., https://domain.atlassian.net)",
    )
    parser.add_argument(
        "--page-ids",
        nargs="+",
        required=True,
        help="Confluence page IDs to check for changes",
    )

    # Auth options: PAT (Data Center/Server) or email+token (Cloud)
    auth_group = parser.add_mutually_exclusive_group(required=True)
    auth_group.add_argument(
        "--auth-pat",
        default=None,
        help="Personal Access Token for Confluence Data Center/Server",
    )
    auth_group.add_argument(
        "--auth-email",
        default=None,
        help="Atlassian account email for Cloud authentication (requires --auth-token)",
    )
    parser.add_argument(
        "--auth-token",
        default=None,
        help="Atlassian API token (required with --auth-email)",
    )
    parser.add_argument(
        "--test-cases-dir",
        default="test-cases",
        help="Test cases directory (default: test-cases)",
    )
    parser.add_argument(
        "--output",
        default=None,
        help="Output file path (default: stdout)",
    )

    args = parser.parse_args()

    # Build auth headers
    if args.auth_pat:
        headers = make_pat_header(args.auth_pat)
    else:
        if not args.auth_token:
            parser.error("--auth-token is required when using --auth-email")
        headers = make_auth_header(args.auth_email, args.auth_token)
    headers["Accept"] = "application/json"

    cache_dir = os.path.join(args.test_cases_dir, "_wiki-cache")

    report = detect_wiki_impact(
        args.base_url,
        args.page_ids,
        headers,
        cache_dir,
        args.test_cases_dir,
    )

    # Output
    if args.output:
        write_yaml(args.output, report)
        print(f"\nReport written to {args.output}", file=sys.stderr)
    else:
        print(dump_yaml_string(report))

    # Print summary
    summary = report["wiki_impact_summary"]
    print(
        f"\nSummary: {summary['pages_with_changes']}/{summary['total_pages_checked']} pages changed, "
        f"{summary['total_linked_test_cases']} linked test cases",
        file=sys.stderr,
    )


if __name__ == "__main__":
    main()
