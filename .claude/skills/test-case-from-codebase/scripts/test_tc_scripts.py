#!/usr/bin/env python3
"""Test suite for the test case change detection toolchain.

Covers: tc_utils (YAML, hashing, parsing, extraction), generate_metadata,
and detect_impact (3-level detection with mock data).

Run: python -m pytest test_tc_scripts.py -v
  or: python test_tc_scripts.py
"""

import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from tc_utils import (
    _extract_brace_body,
    _simple_yaml_parse,
    compute_hash,
    detect_language,
    dump_yaml_string,
    extract_functions,
    extract_imports,
    load_yaml,
    normalize_whitespace,
    parse_frontmatter,
    write_yaml,
)

from detect_impact import (
    build_report,
    detect_level1,
    detect_level2,
    detect_level3,
)


# ─────────────────────────────────────────────────
# tc_utils tests
# ─────────────────────────────────────────────────


class TestComputeHash(unittest.TestCase):
    def test_basic_hash(self):
        h = compute_hash("hello", 8)
        self.assertEqual(len(h), 8)
        self.assertTrue(all(c in "0123456789abcdef" for c in h))

    def test_deterministic(self):
        self.assertEqual(compute_hash("test", 16), compute_hash("test", 16))

    def test_different_lengths(self):
        h8 = compute_hash("data", 8)
        h16 = compute_hash("data", 16)
        self.assertEqual(len(h8), 8)
        self.assertEqual(len(h16), 16)
        self.assertTrue(h16.startswith(h8))


class TestNormalizeWhitespace(unittest.TestCase):
    def test_collapse_whitespace(self):
        result = normalize_whitespace("  foo  \n  bar  \n  baz  ")
        self.assertEqual(result, "foo bar baz")

    def test_skip_blank_lines(self):
        result = normalize_whitespace("a\n\n\nb")
        self.assertEqual(result, "a b")

    def test_preserves_hash_in_strings(self):
        """Regression: must NOT strip # inside strings."""
        result = normalize_whitespace('color = "#ff0000"')
        self.assertIn("#ff0000", result)

    def test_preserves_double_slash_in_urls(self):
        """Regression: must NOT strip // inside strings."""
        result = normalize_whitespace('url = "https://example.com"')
        self.assertIn("https://example.com", result)


class TestDetectLanguage(unittest.TestCase):
    def test_typescript(self):
        self.assertEqual(detect_language("src/foo.ts"), "typescript")
        self.assertEqual(detect_language("src/bar.tsx"), "typescript")

    def test_python(self):
        self.assertEqual(detect_language("lib/main.py"), "python")

    def test_go(self):
        self.assertEqual(detect_language("cmd/server.go"), "go")

    def test_unknown(self):
        self.assertIsNone(detect_language("readme.md"))


class TestExtractImports(unittest.TestCase):
    def test_typescript_imports(self):
        code = '''
import { foo } from './foo';
import bar from "../bar";
const baz = require('./baz');
import('./dynamic');
'''
        imports = extract_imports(code, "typescript")
        self.assertIn("./foo", imports)
        self.assertIn("../bar", imports)
        self.assertIn("./baz", imports)
        self.assertIn("./dynamic", imports)

    def test_python_imports(self):
        code = '''
import os
from pathlib import Path
import sys
from . import utils
'''
        imports = extract_imports(code, "python")
        self.assertIn("os", imports)
        self.assertIn("pathlib", imports)
        self.assertIn("sys", imports)

    def test_go_single_import(self):
        code = 'import "fmt"\n'
        imports = extract_imports(code, "go")
        self.assertIn("fmt", imports)

    def test_go_multiline_import(self):
        code = '''
import (
    "fmt"
    "os"
    "strings"
)
'''
        imports = extract_imports(code, "go")
        self.assertIn("fmt", imports)
        self.assertIn("os", imports)
        self.assertIn("strings", imports)

    def test_go_no_false_positives_from_strings(self):
        """Go import pattern should NOT match arbitrary strings in code."""
        code = '''
import "fmt"

func main() {
    fmt.Println("hello world")
    x := "not an import"
}
'''
        imports = extract_imports(code, "go")
        self.assertIn("fmt", imports)
        self.assertNotIn("hello world", imports)
        self.assertNotIn("not an import", imports)


class TestExtractFunctions(unittest.TestCase):
    def test_python_functions(self):
        code = '''
def foo(x, y):
    return x + y

def bar(name: str) -> str:
    return f"hello {name}"
'''
        funcs = extract_functions(code, "python", filepath="test.py")
        names = [f["name"] for f in funcs]
        self.assertIn("foo", names)
        self.assertIn("bar", names)
        for f in funcs:
            self.assertIn("signature_hash", f)
            self.assertIn("body_hash", f)
            self.assertEqual(len(f["signature_hash"]), 8)
            self.assertEqual(len(f["body_hash"]), 16)

    def test_typescript_functions(self):
        code = '''
function greet(name: string): string {
    return `Hello ${name}`;
}

const add = (a: number, b: number) => {
    return a + b;
};
'''
        funcs = extract_functions(code, "typescript")
        names = [f["name"] for f in funcs]
        self.assertIn("greet", names)
        self.assertIn("add", names)

    def test_duplicate_names_disambiguated(self):
        """Same-name methods in different classes get _L{line} suffix."""
        code = '''
class User {
    validate(data) {
        return true;
    }
}

class Order {
    validate(data) {
        return false;
    }
}
'''
        funcs = extract_functions(code, "typescript")
        names = [f["name"] for f in funcs]
        # First one keeps its name, second one gets _L suffix
        has_validate = any(n == "validate" for n in names)
        has_disambiguated = any(n.startswith("validate_L") for n in names)
        self.assertTrue(has_validate)
        self.assertTrue(has_disambiguated)

    def test_python_functions_sorted_by_line(self):
        """Python functions should be in source order."""
        code = '''
def second():
    pass

def first():
    pass
'''
        funcs = extract_functions(code, "python", filepath="test.py")
        self.assertEqual(funcs[0]["name"], "second")
        self.assertEqual(funcs[1]["name"], "first")
        self.assertLess(funcs[0]["line_range"][0], funcs[1]["line_range"][0])


class TestExtractBraceBody(unittest.TestCase):
    def test_simple_function(self):
        lines = [
            "function foo() {",
            "  return 1;",
            "}",
        ]
        body, end = _extract_brace_body(lines, 0)
        self.assertEqual(end, 3)
        self.assertIn("return 1", body)

    def test_braces_in_string_ignored(self):
        """Braces inside strings should not affect counting."""
        lines = [
            'function foo() {',
            '  return "{not a brace}";',
            '}',
        ]
        body, end = _extract_brace_body(lines, 0)
        self.assertEqual(end, 3)

    def test_template_literal_braces_ignored(self):
        lines = [
            "function foo() {",
            "  return `Hello ${name}`;",
            "}",
        ]
        body, end = _extract_brace_body(lines, 0)
        self.assertEqual(end, 3)


class TestSimpleYamlParse(unittest.TestCase):
    def test_flat_dict(self):
        text = "name: John\nage: 30\nactive: true"
        result = _simple_yaml_parse(text)
        self.assertEqual(result["name"], "John")
        self.assertEqual(result["age"], 30)
        self.assertEqual(result["active"], True)

    def test_empty_value_becomes_none(self):
        """Keys with no value and no children should be None (matching PyYAML)."""
        text = "name: John\nnotes:"
        result = _simple_yaml_parse(text)
        self.assertEqual(result["name"], "John")
        self.assertIsNone(result["notes"])

    def test_list(self):
        text = "items:\n  - foo\n  - bar\n  - baz"
        result = _simple_yaml_parse(text)
        self.assertEqual(result["items"], ["foo", "bar", "baz"])

    def test_quoted_string(self):
        text = 'title: "Hello World"'
        result = _simple_yaml_parse(text)
        self.assertEqual(result["title"], "Hello World")


class TestParseFrontmatter(unittest.TestCase):
    def test_valid_frontmatter(self):
        with tempfile.NamedTemporaryFile(mode="w", suffix=".md", delete=False) as f:
            f.write("---\nid: TC-TEST-001\ntitle: Test\n---\n\n## Body\n")
            f.flush()
            meta, body = parse_frontmatter(f.name)
        os.unlink(f.name)
        self.assertEqual(meta["id"], "TC-TEST-001")
        self.assertIn("Body", body)

    def test_no_frontmatter(self):
        with tempfile.NamedTemporaryFile(mode="w", suffix=".md", delete=False) as f:
            f.write("# Just a header\n\nSome text.\n")
            f.flush()
            meta, body = parse_frontmatter(f.name)
        os.unlink(f.name)
        self.assertIsNone(meta)

    def test_missing_file(self):
        meta, body = parse_frontmatter("/nonexistent/file.md")
        self.assertIsNone(meta)


class TestYamlIO(unittest.TestCase):
    def test_roundtrip(self):
        data = {
            "generated_at": "2025-06-15",
            "files": {
                "src/foo.ts": {
                    "imports": ["src/bar.ts"],
                    "imported_by": [],
                },
            },
        }
        with tempfile.NamedTemporaryFile(suffix=".yaml", delete=False) as f:
            path = f.name
        try:
            write_yaml(path, data)
            loaded = load_yaml(path)
            self.assertEqual(loaded["generated_at"], "2025-06-15")
            self.assertIn("src/foo.ts", loaded["files"])
        finally:
            os.unlink(path)

    def test_dump_yaml_string(self):
        data = {"key": "value", "count": 42}
        result = dump_yaml_string(data)
        self.assertIn("key", result)
        self.assertIn("42", result)


# ─────────────────────────────────────────────────
# detect_impact tests
# ─────────────────────────────────────────────────


def _make_tc(tc_id, source_files=None, source_functions=None, dependencies=None):
    """Helper to create a test case dict for testing."""
    return {
        "id": tc_id,
        "file": f"test/{tc_id}.md",
        "meta": {"id": tc_id},
        "source_files": source_files or [],
        "source_functions": source_functions or [],
        "dependencies": dependencies or [],
    }


class TestDetectLevel1(unittest.TestCase):
    def test_direct_match_source_files(self):
        tcs = [_make_tc("TC-001", source_files=["src/auth.ts"])]
        result = detect_level1(tcs, ["src/auth.ts"])
        self.assertIn("TC-001", result)
        self.assertEqual(result["TC-001"]["detection_level"], 1)

    def test_no_match(self):
        tcs = [_make_tc("TC-001", source_files=["src/auth.ts"])]
        result = detect_level1(tcs, ["src/unrelated.ts"])
        self.assertEqual(len(result), 0)

    def test_match_via_source_functions(self):
        tcs = [_make_tc("TC-001", source_functions=[
            {"file": "src/auth.ts", "function": "login", "signature_hash": "aabbccdd"}
        ])]
        result = detect_level1(tcs, ["src/auth.ts"])
        self.assertIn("TC-001", result)


class TestDetectLevel2(unittest.TestCase):
    def test_hop1_transitive(self):
        tcs = [_make_tc("TC-001", source_files=["src/service.ts"])]
        dep_graph = {
            "files": {
                "src/model.ts": {
                    "imports": [],
                    "imported_by": ["src/service.ts"],
                },
                "src/service.ts": {
                    "imports": ["src/model.ts"],
                    "imported_by": [],
                },
            }
        }
        result = detect_level2(tcs, ["src/model.ts"], dep_graph, set())
        self.assertIn("TC-001", result)
        self.assertEqual(result["TC-001"]["hops"], 1)
        self.assertEqual(result["TC-001"]["via_file"], "src/service.ts")

    def test_skip_already_in_level1(self):
        tcs = [_make_tc("TC-001", source_files=["src/service.ts"])]
        dep_graph = {
            "files": {
                "src/model.ts": {"imports": [], "imported_by": ["src/service.ts"]},
                "src/service.ts": {"imports": ["src/model.ts"], "imported_by": []},
            }
        }
        result = detect_level2(tcs, ["src/model.ts"], dep_graph, {"TC-001"})
        self.assertEqual(len(result), 0)

    def test_no_dep_graph(self):
        tcs = [_make_tc("TC-001", source_files=["src/service.ts"])]
        result = detect_level2(tcs, ["src/model.ts"], None, set())
        self.assertEqual(len(result), 0)

    def test_deterministic_via_file(self):
        """via_file should prefer hop1 over hop2, and be sorted alphabetically."""
        tcs = [_make_tc("TC-001", source_files=["src/b.ts", "src/a.ts"])]
        dep_graph = {
            "files": {
                "src/model.ts": {
                    "imports": [],
                    "imported_by": ["src/a.ts", "src/b.ts"],
                },
                "src/a.ts": {"imports": ["src/model.ts"], "imported_by": []},
                "src/b.ts": {"imports": ["src/model.ts"], "imported_by": []},
            }
        }
        result = detect_level2(tcs, ["src/model.ts"], dep_graph, set())
        self.assertIn("TC-001", result)
        # Should pick "src/a.ts" (alphabetically first among hop1)
        self.assertEqual(result["TC-001"]["via_file"], "src/a.ts")
        self.assertEqual(result["TC-001"]["hops"], 1)


class TestDetectLevel3(unittest.TestCase):
    def test_signature_changed_is_high(self):
        tc = _make_tc("TC-001", source_functions=[
            {"file": "src/auth.ts", "function": "login", "signature_hash": "aabbccdd"}
        ])
        impacts = {
            "TC-001": {
                "test_case": tc,
                "changed_files": ["src/auth.ts"],
                "detection_level": 1,
            }
        }
        fingerprints = {
            "files": {
                "src/auth.ts": {
                    "functions": {
                        "login": {
                            "signature_hash": "11223344",  # different!
                            "body_hash": "aabbccdd11223344",
                        }
                    }
                }
            }
        }
        detect_level3(impacts, fingerprints, source_root=None)
        self.assertEqual(impacts["TC-001"]["impact_level"], "high")
        self.assertIn("signature changed", impacts["TC-001"]["reason"])

    def test_body_changed_is_medium(self):
        tc = _make_tc("TC-001", source_functions=[
            {"file": "src/auth.ts", "function": "login", "signature_hash": "aabbccdd"}
        ])
        impacts = {
            "TC-001": {
                "test_case": tc,
                "changed_files": ["src/auth.ts"],
                "detection_level": 1,
            }
        }
        fingerprints = {
            "files": {
                "src/auth.ts": {
                    "functions": {
                        "login": {
                            "signature_hash": "aabbccdd",  # same
                            "body_hash": "different1234567",  # different!
                        }
                    }
                }
            }
        }
        detect_level3(impacts, fingerprints, source_root=None)
        self.assertEqual(impacts["TC-001"]["impact_level"], "medium")

    def test_no_fingerprints_defaults_medium(self):
        tc = _make_tc("TC-001", source_functions=[
            {"file": "src/auth.ts", "function": "login"}
        ])
        impacts = {
            "TC-001": {
                "test_case": tc,
                "changed_files": ["src/auth.ts"],
                "detection_level": 1,
            }
        }
        detect_level3(impacts, None, source_root=None)
        self.assertEqual(impacts["TC-001"]["impact_level"], "medium")

    def test_legacy_tc_no_functions(self):
        tc = _make_tc("TC-001", source_files=["src/auth.ts"])
        impacts = {
            "TC-001": {
                "test_case": tc,
                "changed_files": ["src/auth.ts"],
                "detection_level": 1,
            }
        }
        fingerprints = {"files": {}}
        detect_level3(impacts, fingerprints, source_root=None)
        self.assertEqual(impacts["TC-001"]["impact_level"], "medium")
        self.assertIn("legacy", impacts["TC-001"]["reason"])


class TestBuildReport(unittest.TestCase):
    def test_report_structure(self):
        tc = _make_tc("TC-001", source_files=["src/auth.ts"])
        impacts = {
            "TC-001": {
                "test_case": tc,
                "changed_files": ["src/auth.ts"],
                "detection_level": 1,
                "impact_level": "high",
                "reason": "Signature changed",
            }
        }
        report = build_report(impacts, ["src/auth.ts"])
        self.assertIn("detection_summary", report)
        self.assertIn("impacted_test_cases", report)
        self.assertEqual(report["detection_summary"]["total_changed_files"], 1)
        self.assertEqual(report["detection_summary"]["total_impacted_test_cases"], 1)
        self.assertEqual(len(report["impacted_test_cases"]), 1)
        self.assertEqual(report["impacted_test_cases"][0]["test_case"], "TC-001")

    def test_sorted_by_impact(self):
        impacts = {
            "TC-LOW": {
                "test_case": _make_tc("TC-LOW"),
                "changed_files": [],
                "detection_level": 1,
                "impact_level": "low",
                "reason": "low",
            },
            "TC-HIGH": {
                "test_case": _make_tc("TC-HIGH"),
                "changed_files": [],
                "detection_level": 1,
                "impact_level": "high",
                "reason": "high",
            },
        }
        report = build_report(impacts, [])
        self.assertEqual(report["impacted_test_cases"][0]["impact_level"], "high")
        self.assertEqual(report["impacted_test_cases"][1]["impact_level"], "low")


if __name__ == "__main__":
    unittest.main()
