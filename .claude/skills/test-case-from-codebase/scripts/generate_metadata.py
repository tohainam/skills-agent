#!/usr/bin/env python3
"""Generate _dependency-graph.yaml and _fingerprints.yaml from source code.

Scans source files, parses imports via regex (or Python ast), builds
bidirectional dependency graph, and extracts function-level fingerprints.

Usage:
    python generate_metadata.py --source-root src/ --test-cases-dir test-cases/
    python generate_metadata.py --source-root src/ --test-cases-dir test-cases/ --languages ts,py
    python generate_metadata.py --source-root src/ --test-cases-dir test-cases/ --only graph
    python generate_metadata.py --source-root src/ --test-cases-dir test-cases/ --only fingerprints

Output:
    test-cases/_dependency-graph.yaml
    test-cases/_fingerprints.yaml
"""

import argparse
import os
import sys
from datetime import date

# Add script directory to path so tc_utils can be imported when running directly
# (e.g. python scripts/generate_metadata.py). __init__.py also exists for package imports.
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from tc_utils import (
    LANGUAGE_EXTENSIONS,
    detect_language,
    extract_functions,
    extract_imports,
    resolve_import_path,
    scan_source_files,
    write_yaml,
)


def build_dependency_graph(source_root, languages=None):
    """Scan source files and build bidirectional import graph.

    Returns dict:
        {
            "generated_at": "2025-06-15",
            "source_root": "src/",
            "files": {
                "src/foo.ts": {
                    "imports": ["src/bar.ts"],
                    "imported_by": []
                },
                ...
            }
        }
    """
    files_data = {}

    # Phase 1: Collect all files and their imports
    for rel_path, full_path in scan_source_files(source_root, languages):
        language = detect_language(full_path)
        if not language:
            continue

        try:
            with open(full_path, "r", encoding="utf-8", errors="replace") as f:
                source_text = f.read()
        except (OSError, IOError):
            continue

        raw_imports = extract_imports(source_text, language)

        # Resolve relative imports to project-relative paths
        resolved = []
        for imp in raw_imports:
            resolved_path = resolve_import_path(imp, rel_path, source_root)
            # Only include project-internal imports (not node_modules/stdlib)
            if resolved_path.startswith(".") or "/" in imp and not imp.startswith("@"):
                # It's a relative import that was resolved
                resolved.append(resolved_path)
            elif imp.startswith("."):
                resolved.append(resolved_path)

        files_data[rel_path] = {
            "imports": sorted(set(resolved)),
            "imported_by": [],
        }

    # Phase 2: Build reverse mapping (imported_by)
    for filepath, data in files_data.items():
        for imported_file in data["imports"]:
            if imported_file in files_data:
                if filepath not in files_data[imported_file]["imported_by"]:
                    files_data[imported_file]["imported_by"].append(filepath)

    # Sort imported_by lists
    for data in files_data.values():
        data["imported_by"] = sorted(data["imported_by"])

    return {
        "generated_at": date.today().isoformat(),
        "source_root": source_root.rstrip("/") + "/",
        "files": files_data,
    }


def build_fingerprints(source_root, languages=None):
    """Scan source files and extract function-level fingerprints.

    Returns dict:
        {
            "generated_at": "2025-06-15",
            "files": {
                "src/foo.ts": {
                    "functions": {
                        "myFunc": {
                            "signature": "myFunc(a: string, b: number)",
                            "signature_hash": "a1b2c3d4",
                            "body_hash": "1a2b3c4d5e6f7a8b",
                            "line_range": [10, 25]
                        }
                    }
                }
            }
        }
    """
    files_data = {}

    for rel_path, full_path in scan_source_files(source_root, languages):
        language = detect_language(full_path)
        if not language:
            continue

        try:
            with open(full_path, "r", encoding="utf-8", errors="replace") as f:
                source_text = f.read()
        except (OSError, IOError):
            continue

        functions = extract_functions(source_text, language, filepath=full_path)
        if not functions:
            continue

        func_dict = {}
        for func in functions:
            func_dict[func["name"]] = {
                "signature": func["signature"],
                "signature_hash": func["signature_hash"],
                "body_hash": func["body_hash"],
                "line_range": func["line_range"],
            }

        files_data[rel_path] = {"functions": func_dict}

    return {
        "generated_at": date.today().isoformat(),
        "files": files_data,
    }


def main():
    parser = argparse.ArgumentParser(
        description="Generate _dependency-graph.yaml and _fingerprints.yaml from source code."
    )
    parser.add_argument(
        "--source-root",
        required=True,
        help="Root directory of source code (e.g., src/)",
    )
    parser.add_argument(
        "--test-cases-dir",
        required=True,
        help="Directory containing test cases (output location for metadata files)",
    )
    parser.add_argument(
        "--languages",
        default=None,
        help="Comma-separated list of languages to scan (e.g., ts,py). "
             "Defaults to all supported: " + ", ".join(LANGUAGE_EXTENSIONS.keys()),
    )
    parser.add_argument(
        "--only",
        choices=["graph", "fingerprints"],
        default=None,
        help="Generate only one type of metadata file",
    )

    args = parser.parse_args()

    source_root = args.source_root
    test_cases_dir = args.test_cases_dir

    if not os.path.isdir(source_root):
        print(f"Error: source root '{source_root}' is not a directory", file=sys.stderr)
        sys.exit(1)

    os.makedirs(test_cases_dir, exist_ok=True)

    # Parse languages
    languages = None
    if args.languages:
        lang_map = {"ts": "typescript", "tsx": "typescript", "js": "javascript",
                     "jsx": "javascript", "py": "python", "go": "go",
                     "typescript": "typescript", "javascript": "javascript",
                     "python": "python"}
        languages = []
        for lang in args.languages.split(","):
            lang = lang.strip().lower()
            mapped = lang_map.get(lang, lang)
            if mapped not in LANGUAGE_EXTENSIONS:
                print(f"Warning: unknown language '{lang}', skipping", file=sys.stderr)
            elif mapped not in languages:
                languages.append(mapped)

    # Generate dependency graph
    if args.only != "fingerprints":
        print("Scanning source files for imports...", file=sys.stderr)
        graph = build_dependency_graph(source_root, languages)
        graph_path = os.path.join(test_cases_dir, "_dependency-graph.yaml")
        write_yaml(graph_path, graph)
        file_count = len(graph.get("files", {}))
        total_imports = sum(
            len(f.get("imports", [])) for f in graph.get("files", {}).values()
        )
        print(
            f"Wrote {graph_path}: {file_count} files, {total_imports} import edges",
            file=sys.stderr,
        )

    # Generate fingerprints
    if args.only != "graph":
        print("Extracting function fingerprints...", file=sys.stderr)
        fingerprints = build_fingerprints(source_root, languages)
        fp_path = os.path.join(test_cases_dir, "_fingerprints.yaml")
        write_yaml(fp_path, fingerprints)
        file_count = len(fingerprints.get("files", {}))
        total_funcs = sum(
            len(f.get("functions", {})) for f in fingerprints.get("files", {}).values()
        )
        print(
            f"Wrote {fp_path}: {file_count} files, {total_funcs} functions",
            file=sys.stderr,
        )

    print("Done.", file=sys.stderr)


if __name__ == "__main__":
    main()
