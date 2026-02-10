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
    merge_wiki_impacts,
)

from tc_utils import parse_wiki_sources, find_test_cases_by_wiki_page
from wiki_fetcher import make_auth_header, make_pat_header, extract_image_refs, convert_storage_to_markdown
from wiki_diff import diff_versions, classify_wiki_change_impact
from ocr_images import ocr_image, ocr_image_multi_pass, split_language_groups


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


# ─────────────────────────────────────────────────
# Wiki-related pure function tests
# ─────────────────────────────────────────────────


class TestParseWikiSources(unittest.TestCase):
    def test_valid_wiki_sources(self):
        frontmatter = {
            "id": "TC-001",
            "wiki_sources": [
                {"page_id": "12345", "title": "Login Spec"},
                {"page_id": "67890", "title": "Auth Overview"},
            ],
        }
        result = parse_wiki_sources(frontmatter)
        self.assertEqual(len(result), 2)
        self.assertEqual(result[0]["page_id"], "12345")
        self.assertEqual(result[1]["page_id"], "67890")

    def test_no_wiki_sources(self):
        frontmatter = {"id": "TC-001", "title": "Test Case"}
        result = parse_wiki_sources(frontmatter)
        self.assertEqual(result, [])

    def test_invalid_wiki_sources(self):
        # Non-list wiki_sources
        frontmatter = {"wiki_sources": "not-a-list"}
        result = parse_wiki_sources(frontmatter)
        self.assertEqual(result, [])

        # Entries without page_id are filtered out
        frontmatter = {
            "wiki_sources": [
                {"page_id": "12345", "title": "Good"},
                {"title": "Missing page_id"},
                "not-a-dict",
            ]
        }
        result = parse_wiki_sources(frontmatter)
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["page_id"], "12345")


class TestFindTestCasesByWikiPage(unittest.TestCase):
    def test_find_matching(self):
        tmp_dir = tempfile.mkdtemp()
        try:
            # TC with wiki_sources referencing page 12345
            tc1_path = os.path.join(tmp_dir, "tc-login.md")
            with open(tc1_path, "w", encoding="utf-8") as f:
                f.write(
                    "---\n"
                    "id: TC-LOGIN-001\n"
                    "wiki_sources:\n"
                    "  - page_id: '12345'\n"
                    "    title: Login Spec\n"
                    "---\n\n"
                    "## Steps\n"
                )
            # TC without wiki_sources referencing page 12345
            tc2_path = os.path.join(tmp_dir, "tc-signup.md")
            with open(tc2_path, "w", encoding="utf-8") as f:
                f.write(
                    "---\n"
                    "id: TC-SIGNUP-001\n"
                    "wiki_sources:\n"
                    "  - page_id: '99999'\n"
                    "    title: Signup Spec\n"
                    "---\n\n"
                    "## Steps\n"
                )
            results = find_test_cases_by_wiki_page(tmp_dir, "12345")
            self.assertEqual(len(results), 1)
            self.assertEqual(results[0]["id"], "TC-LOGIN-001")
        finally:
            for fname in os.listdir(tmp_dir):
                os.unlink(os.path.join(tmp_dir, fname))
            os.rmdir(tmp_dir)

    def test_no_match(self):
        tmp_dir = tempfile.mkdtemp()
        try:
            tc_path = os.path.join(tmp_dir, "tc-other.md")
            with open(tc_path, "w", encoding="utf-8") as f:
                f.write(
                    "---\n"
                    "id: TC-OTHER-001\n"
                    "wiki_sources:\n"
                    "  - page_id: '99999'\n"
                    "    title: Other Spec\n"
                    "---\n\n"
                    "## Steps\n"
                )
            results = find_test_cases_by_wiki_page(tmp_dir, "12345")
            self.assertEqual(len(results), 0)
        finally:
            os.unlink(tc_path)
            os.rmdir(tmp_dir)


class TestMakeAuthHeader(unittest.TestCase):
    def test_basic_header(self):
        import base64
        header = make_auth_header("user@example.com", "my-api-token")
        self.assertIn("Authorization", header)
        self.assertTrue(header["Authorization"].startswith("Basic "))
        # Decode and verify
        encoded = header["Authorization"].split(" ", 1)[1]
        decoded = base64.b64decode(encoded).decode("utf-8")
        self.assertEqual(decoded, "user@example.com:my-api-token")

    def test_special_chars(self):
        import base64
        # Tokens with =, +, / that break curl -u
        token = "abc+def/ghi=jkl=="
        header = make_auth_header("user@example.com", token)
        encoded = header["Authorization"].split(" ", 1)[1]
        decoded = base64.b64decode(encoded).decode("utf-8")
        self.assertEqual(decoded, f"user@example.com:{token}")


class TestMakePATHeader(unittest.TestCase):
    def test_bearer_format(self):
        header = make_pat_header("my-personal-access-token")
        self.assertIn("Authorization", header)
        self.assertEqual(header["Authorization"], "Bearer my-personal-access-token")

    def test_token_with_special_chars(self):
        token = "NjY0NTM5MTkzNjU3Okj+XGkLD6R7HGn/abc="
        header = make_pat_header(token)
        self.assertEqual(header["Authorization"], f"Bearer {token}")


class TestExtractImageRefs(unittest.TestCase):
    def test_ac_image_attachment(self):
        html = '<ac:image><ri:attachment ri:filename="diagram.png"/></ac:image>'
        refs = extract_image_refs(html)
        self.assertEqual(len(refs), 1)
        self.assertEqual(refs[0]["type"], "ac:image")
        self.assertEqual(refs[0]["filename"], "diagram.png")

    def test_img_tag(self):
        html = '<img src="https://example.com/photo.jpg"/>'
        refs = extract_image_refs(html)
        self.assertEqual(len(refs), 1)
        self.assertEqual(refs[0]["type"], "img")
        self.assertEqual(refs[0]["src"], "https://example.com/photo.jpg")
        self.assertEqual(refs[0]["filename"], "photo.jpg")

    def test_ac_image_url(self):
        html = '<ac:image><ri:url ri:value="https://example.com/img.png"/></ac:image>'
        refs = extract_image_refs(html)
        self.assertEqual(len(refs), 1)
        self.assertEqual(refs[0]["type"], "ac:image-url")
        self.assertEqual(refs[0]["src"], "https://example.com/img.png")
        self.assertEqual(refs[0]["filename"], "img.png")


class TestConvertStorageToMarkdown(unittest.TestCase):
    def test_headings(self):
        html = "<h1>Title</h1><h2>Sub</h2>"
        result = convert_storage_to_markdown(html)
        self.assertIn("# Title", result)
        self.assertIn("## Sub", result)

    def test_paragraph(self):
        html = "<p>Hello world</p>"
        result = convert_storage_to_markdown(html)
        self.assertIn("Hello world", result)

    def test_list(self):
        html = "<ul><li>A</li><li>B</li></ul>"
        result = convert_storage_to_markdown(html)
        self.assertIn("- A", result)
        self.assertIn("- B", result)

    def test_table(self):
        html = "<table><tr><th>H1</th><th>H2</th></tr><tr><td>A</td><td>B</td></tr></table>"
        result = convert_storage_to_markdown(html)
        self.assertIn("H1", result)
        self.assertIn("H2", result)
        self.assertIn("A", result)
        self.assertIn("B", result)
        # Should contain markdown table separator
        self.assertIn("---", result)
        self.assertIn("|", result)

    def test_code_macro(self):
        html = (
            '<ac:structured-macro ac:name="code">'
            '<ac:parameter ac:name="language">python</ac:parameter>'
            '<ac:plain-text-body>print("hi")</ac:plain-text-body>'
            '</ac:structured-macro>'
        )
        result = convert_storage_to_markdown(html)
        self.assertIn("```python", result)
        self.assertIn('print("hi")', result)

    def test_empty_content(self):
        result = convert_storage_to_markdown("")
        self.assertEqual(result, "")


class TestDiffVersions(unittest.TestCase):
    def test_no_changes(self):
        content = "# Intro\n\nSome text here."
        result = diff_versions(content, content)
        self.assertFalse(result["has_changes"])
        self.assertEqual(result["change_ratio"], 0.0)
        self.assertEqual(result["sections_added"], [])
        self.assertEqual(result["sections_removed"], [])
        self.assertEqual(result["sections_modified"], [])

    def test_section_added(self):
        old = "# Intro\n\nIntro text."
        new = "# Intro\n\nIntro text.\n\n## New Section\n\nNew content."
        result = diff_versions(old, new)
        self.assertTrue(result["has_changes"])
        self.assertIn("New Section", result["sections_added"])

    def test_section_removed(self):
        old = "# Intro\n\nIntro text.\n\n## Old\n\nOld content."
        new = "# Intro\n\nIntro text."
        result = diff_versions(old, new)
        self.assertTrue(result["has_changes"])
        self.assertIn("Old", result["sections_removed"])


class TestClassifyWikiChangeImpact(unittest.TestCase):
    def test_no_changes(self):
        diff_result = {
            "has_changes": False,
            "sections_added": [],
            "sections_removed": [],
            "sections_modified": [],
            "sections_unchanged": ["Intro"],
            "unified_diff": "",
            "change_ratio": 0.0,
        }
        result = classify_wiki_change_impact(diff_result)
        self.assertEqual(result["impact_level"], "none")

    def test_sections_removed_is_high(self):
        diff_result = {
            "has_changes": True,
            "sections_added": [],
            "sections_removed": ["Login Flow"],
            "sections_modified": [],
            "sections_unchanged": [],
            "unified_diff": "some diff",
            "change_ratio": 0.2,
        }
        result = classify_wiki_change_impact(diff_result)
        self.assertEqual(result["impact_level"], "high")

    def test_only_additions_is_low(self):
        diff_result = {
            "has_changes": True,
            "sections_added": ["New Feature"],
            "sections_removed": [],
            "sections_modified": [],
            "sections_unchanged": ["Intro"],
            "unified_diff": "some diff",
            "change_ratio": 0.05,
        }
        result = classify_wiki_change_impact(diff_result)
        self.assertEqual(result["impact_level"], "low")


class TestMergeWikiImpacts(unittest.TestCase):
    def test_wiki_only_impact(self):
        all_impacts = {}
        wiki_report = {
            "page_results": [
                {
                    "page_id": "12345",
                    "title": "Login Spec",
                    "impact_level": "medium",
                    "reason": "Sections modified: Login Flow",
                    "linked_test_cases": ["TC-WIKI-001"],
                }
            ]
        }
        wiki_only = merge_wiki_impacts(all_impacts, wiki_report)
        self.assertIn("TC-WIKI-001", wiki_only)
        self.assertIn("TC-WIKI-001", all_impacts)
        self.assertEqual(all_impacts["TC-WIKI-001"]["impact_level"], "medium")
        self.assertEqual(all_impacts["TC-WIKI-001"]["match_type"], "wiki")

    def test_merge_higher_wiki(self):
        all_impacts = {
            "TC-001": {
                "test_case": _make_tc("TC-001"),
                "changed_files": ["src/auth.ts"],
                "detection_level": 1,
                "impact_level": "medium",
                "reason": "Function body changed",
            }
        }
        wiki_report = {
            "page_results": [
                {
                    "page_id": "12345",
                    "title": "Login Spec",
                    "impact_level": "high",
                    "reason": "Sections removed: Login Flow",
                    "linked_test_cases": ["TC-001"],
                }
            ]
        }
        merge_wiki_impacts(all_impacts, wiki_report)
        self.assertEqual(all_impacts["TC-001"]["impact_level"], "high")
        self.assertIn("wiki_change", all_impacts["TC-001"])

    def test_merge_lower_wiki(self):
        all_impacts = {
            "TC-001": {
                "test_case": _make_tc("TC-001"),
                "changed_files": ["src/auth.ts"],
                "detection_level": 1,
                "impact_level": "high",
                "reason": "Signature changed",
            }
        }
        wiki_report = {
            "page_results": [
                {
                    "page_id": "12345",
                    "title": "Login Spec",
                    "impact_level": "low",
                    "reason": "Sections added: New Feature",
                    "linked_test_cases": ["TC-001"],
                }
            ]
        }
        merge_wiki_impacts(all_impacts, wiki_report)
        # Should stay HIGH since code impact was higher
        self.assertEqual(all_impacts["TC-001"]["impact_level"], "high")
        # But wiki_change info should still be attached
        self.assertIn("wiki_change", all_impacts["TC-001"])


# ─────────────────────────────────────────────────
# OCR tests (with mock EasyOCR reader)
# ─────────────────────────────────────────────────


class _MockReader:
    """Mock EasyOCR reader that returns controlled results."""

    def __init__(self, results):
        """results: list of (bbox, text, confidence) tuples."""
        self._results = results

    def readtext(self, image_path):
        return self._results


class TestOcrImageReturnsConfidence(unittest.TestCase):
    def test_returns_tuple(self):
        reader = _MockReader([
            ([0, 0, 100, 20], "Hello World", 0.95),
            ([0, 20, 100, 40], "Second line", 0.85),
        ])
        text, confidence = ocr_image(reader, "fake.png")
        self.assertIsInstance(text, str)
        self.assertIsInstance(confidence, float)
        self.assertIn("Hello World", text)
        self.assertIn("Second line", text)
        self.assertAlmostEqual(confidence, 0.90, places=2)

    def test_empty_results(self):
        reader = _MockReader([])
        text, confidence = ocr_image(reader, "fake.png")
        self.assertEqual(text, "")
        self.assertEqual(confidence, 0.0)


class TestOcrMultiPassPicksHighestConfidence(unittest.TestCase):
    def test_picks_higher_confidence_not_longer_text(self):
        """Simulates the Japanese OCR bug: short correct text (high confidence)
        vs long garbage text (low confidence). Should pick high confidence."""
        # Reader 1: English reader produces long garbage from Japanese image
        garbage_reader = _MockReader([
            ([0, 0, 100, 20], "RoitRkoprstfco", 0.15),
            ([0, 20, 100, 40], "Jz7ti2iAbcDefGhij", 0.12),
            ([0, 40, 100, 60], "XyZqWerTyUiOp", 0.10),
        ])
        # Reader 2: Japanese reader produces correct but shorter text
        correct_reader = _MockReader([
            ([0, 0, 100, 20], "日本語テスト", 0.92),
            ([0, 20, 100, 40], "正しいテキスト", 0.88),
        ])
        result = ocr_image_multi_pass([garbage_reader, correct_reader], "fake.png")
        # Should pick the Japanese text (higher confidence), not the longer garbage
        self.assertIn("日本語テスト", result)
        self.assertNotIn("RoitRkoprstfco", result)

    def test_all_readers_fail_returns_empty(self):
        class _FailReader:
            def readtext(self, path):
                raise RuntimeError("OCR failed")

        result = ocr_image_multi_pass([_FailReader(), _FailReader()], "fake.png")
        self.assertEqual(result, "")


class TestSplitLanguageGroups(unittest.TestCase):
    def test_latin_only(self):
        groups = split_language_groups(["en", "vi", "fr"])
        self.assertEqual(len(groups), 1)
        self.assertEqual(groups[0], ["en", "vi", "fr"])

    def test_cjk_split(self):
        groups = split_language_groups(["en", "vi", "ja"])
        self.assertEqual(len(groups), 2)
        self.assertIn(["en", "vi"], groups)
        self.assertIn(["ja", "en"], groups)

    def test_multiple_cjk(self):
        groups = split_language_groups(["en", "ja", "ko"])
        self.assertEqual(len(groups), 3)  # [en], [ja, en], [ko, en]


if __name__ == "__main__":
    unittest.main()
