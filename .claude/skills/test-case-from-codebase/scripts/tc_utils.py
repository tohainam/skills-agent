"""Shared utilities for test case change detection toolchain.

Provides YAML I/O (PyYAML if available, fallback custom writer),
hashing, frontmatter parsing, import resolution, and language-specific
regex patterns for function/import extraction.
"""

import hashlib
import os
import re

# --- YAML I/O (PyYAML preferred, fallback custom) ---

try:
    import yaml

    _HAS_PYYAML = True
except ImportError:
    _HAS_PYYAML = False


def load_yaml(path):
    """Load a YAML file and return parsed dict. Returns None if file missing."""
    if not os.path.isfile(path):
        return None
    with open(path, "r", encoding="utf-8") as f:
        text = f.read()
    if _HAS_PYYAML:
        return yaml.safe_load(text)
    return _simple_yaml_parse(text)


def write_yaml(path, data):
    """Write data to a YAML file."""
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(dump_yaml_string(data))


def dump_yaml_string(data):
    """Serialize data to a YAML string. Public API for YAML output."""
    if _HAS_PYYAML:
        return yaml.dump(data, default_flow_style=False, sort_keys=False, allow_unicode=True)
    return _simple_yaml_dump(data)


# --- Simple YAML fallback (covers subset needed by this toolchain) ---


def _simple_yaml_parse(text):
    """Minimal YAML parser — handles flat dicts, lists, nested dicts (1-2 levels).

    NOT a full YAML parser. Sufficient for _dependency-graph.yaml and
    _fingerprints.yaml produced by this toolchain.
    Only called when PyYAML is not available.
    """
    result = {}
    current_key = None
    current_sub = None
    # Track keys initialized as {} that might need to become None
    # if no children are added (matching PyYAML behavior).
    pending_empty_key = None
    lines = text.split("\n")
    i = 0
    while i < len(lines):
        line = lines[i]
        stripped = line.strip()
        i += 1

        if not stripped or stripped.startswith("#"):
            continue

        indent = len(line) - len(line.lstrip())

        if indent == 0 and ":" in stripped:
            # Finalize previous pending empty key
            if pending_empty_key and isinstance(result.get(pending_empty_key), dict) and not result[pending_empty_key]:
                result[pending_empty_key] = None
            key, _, val = stripped.partition(":")
            key = key.strip()
            val = val.strip()
            if val:
                result[key] = _parse_yaml_value(val)
                current_key = None
                current_sub = None
                pending_empty_key = None
            else:
                result[key] = {}
                current_key = key
                current_sub = None
                pending_empty_key = key
        elif indent > 0 and current_key is not None:
            # Children found — this key is not empty
            pending_empty_key = None
            if stripped.startswith("- "):
                item = stripped[2:].strip()
                container = result[current_key]
                if current_sub and isinstance(container, dict) and current_sub in container:
                    target = container[current_sub]
                    if isinstance(target, list):
                        target.append(_parse_yaml_value(item))
                    else:
                        container[current_sub] = _parse_yaml_value(item)
                else:
                    if isinstance(container, dict) and not current_sub:
                        result[current_key] = [_parse_yaml_value(item)]
                    elif isinstance(container, list):
                        container.append(_parse_yaml_value(item))
            elif ":" in stripped:
                key2, _, val2 = stripped.partition(":")
                key2 = key2.strip()
                val2 = val2.strip()
                container = result[current_key]
                if isinstance(container, dict):
                    if val2:
                        container[key2] = _parse_yaml_value(val2)
                        current_sub = None
                    else:
                        container[key2] = {}
                        current_sub = key2

    # Finalize last pending empty key
    if pending_empty_key and isinstance(result.get(pending_empty_key), dict) and not result[pending_empty_key]:
        result[pending_empty_key] = None

    return result


def _parse_yaml_value(val):
    """Parse a simple YAML scalar value."""
    if val.startswith('"') and val.endswith('"'):
        return val[1:-1]
    if val.startswith("'") and val.endswith("'"):
        return val[1:-1]
    if val.startswith("[") and val.endswith("]"):
        inner = val[1:-1]
        if not inner.strip():
            return []
        return [_parse_yaml_value(v.strip()) for v in inner.split(",")]
    if val.lower() in ("true", "yes"):
        return True
    if val.lower() in ("false", "no"):
        return False
    if val.lower() in ("null", "~", ""):
        return None
    try:
        return int(val)
    except ValueError:
        pass
    try:
        return float(val)
    except ValueError:
        pass
    return val


def _simple_yaml_dump(data, indent=0):
    """Minimal YAML dumper — produces readable YAML for dicts, lists, scalars."""
    lines = []
    prefix = "  " * indent

    if isinstance(data, dict):
        for key, val in data.items():
            if isinstance(val, dict):
                lines.append(f"{prefix}{key}:")
                lines.append(_simple_yaml_dump(val, indent + 1))
            elif isinstance(val, list):
                lines.append(f"{prefix}{key}:")
                for item in val:
                    if isinstance(item, dict):
                        first = True
                        for k2, v2 in item.items():
                            if first:
                                lines.append(f"{prefix}  - {k2}: {_yaml_scalar(v2)}")
                                first = False
                            else:
                                lines.append(f"{prefix}    {k2}: {_yaml_scalar(v2)}")
                    else:
                        lines.append(f"{prefix}  - {_yaml_scalar(item)}")
            else:
                lines.append(f"{prefix}{key}: {_yaml_scalar(val)}")
    elif isinstance(data, list):
        for item in data:
            lines.append(f"{prefix}- {_yaml_scalar(item)}")
    else:
        lines.append(f"{prefix}{_yaml_scalar(data)}")

    return "\n".join(lines)


def _yaml_scalar(val):
    """Format a scalar value for YAML output."""
    if val is None:
        return "null"
    if isinstance(val, bool):
        return "true" if val else "false"
    if isinstance(val, str):
        if any(c in val for c in ":{}[],'\"&*?|->!%@`#") or val != val.strip():
            return f'"{val}"'
        return val
    return str(val)


# --- Frontmatter parsing ---


def parse_frontmatter(md_path):
    """Extract YAML frontmatter from a .md file.

    Returns (metadata_dict, body_text). Returns (None, text) if no frontmatter.
    """
    if not os.path.isfile(md_path):
        return None, ""
    with open(md_path, "r", encoding="utf-8") as f:
        text = f.read()

    if not text.startswith("---"):
        return None, text

    end = text.find("\n---", 3)
    if end == -1:
        return None, text

    front_text = text[4:end].strip()
    body = text[end + 4:]

    if _HAS_PYYAML:
        meta = yaml.safe_load(front_text)
    else:
        meta = _simple_yaml_parse(front_text)

    return meta, body


# --- Hashing ---


def compute_hash(content, length=16):
    """SHA-256 hash of content, truncated to `length` hex chars."""
    h = hashlib.sha256(content.encode("utf-8")).hexdigest()
    return h[:length]


def normalize_whitespace(text):
    """Normalize text for hashing: collapse whitespace, strip blank lines.

    Does NOT attempt to strip comments — naive regex comment removal
    breaks on '#' and '//' inside string literals (e.g. color = "#ff0000",
    url = "https://example.com"). Since this is used only for hashing,
    consistent normalization matters more than perfect comment removal.
    """
    lines = []
    for line in text.split("\n"):
        stripped = line.strip()
        if stripped:
            lines.append(stripped)
    return " ".join(lines)


# --- Import resolution ---


def resolve_import_path(import_str, current_file, source_root):
    """Resolve a relative import string to a project-relative path.

    Handles:
    - Relative paths: ./foo, ../bar
    - Adds common extensions if missing: .ts, .js, .tsx, .jsx, .py
    """
    if not import_str.startswith("."):
        return import_str

    current_dir = os.path.dirname(current_file)
    resolved = os.path.normpath(os.path.join(current_dir, import_str))
    resolved = resolved.replace("\\", "/")

    # If it already has an extension, return as-is
    _, ext = os.path.splitext(resolved)
    if ext:
        return resolved

    # Try common extensions
    extensions = [".ts", ".tsx", ".js", ".jsx", ".py", ".go"]
    for e in extensions:
        candidate = resolved + e
        full_path = os.path.join(source_root, candidate) if source_root else candidate
        if os.path.isfile(full_path):
            return candidate

    # Try index files
    for e in ["/index.ts", "/index.tsx", "/index.js", "/index.jsx"]:
        candidate = resolved + e
        full_path = os.path.join(source_root, candidate) if source_root else candidate
        if os.path.isfile(full_path):
            return candidate

    # Return without extension — best effort
    return resolved


# --- Language-specific patterns ---

# Import patterns per language
IMPORT_PATTERNS = {
    "typescript": [
        # import ... from '...'
        re.compile(r"""import\s+.*?\s+from\s+['"]([^'"]+)['"]"""),
        # import '...'  (side-effect imports)
        re.compile(r"""import\s+['"]([^'"]+)['"]"""),
        # require('...')
        re.compile(r"""require\s*\(\s*['"]([^'"]+)['"]\s*\)"""),
        # dynamic import('...')
        re.compile(r"""import\s*\(\s*['"]([^'"]+)['"]\s*\)"""),
    ],
    "python": [
        # from module import ...
        re.compile(r"""^from\s+([\w.]+)\s+import""", re.MULTILINE),
        # import module
        re.compile(r"""^import\s+([\w.]+)""", re.MULTILINE),
    ],
    "go": [
        # import "path" — single import
        re.compile(r'^import\s+"([^"]+)"', re.MULTILINE),
        # Go multiline imports are handled separately in extract_imports()
    ],
}

# Aliases: js, jsx, tsx all use typescript patterns
IMPORT_PATTERNS["javascript"] = IMPORT_PATTERNS["typescript"]

# Function extraction patterns per language
FUNCTION_PATTERNS = {
    "typescript": [
        # function name(
        re.compile(r"""^(?:export\s+)?(?:async\s+)?function\s+(\w+)\s*\(([^)]*)\)""", re.MULTILINE),
        # const name = (  or  const name = async (
        re.compile(r"""^(?:export\s+)?(?:const|let|var)\s+(\w+)\s*=\s*(?:async\s+)?\(([^)]*)\)""", re.MULTILINE),
        # name(params) {  — method in class/object
        re.compile(r"""^\s+(?:async\s+)?(\w+)\s*\(([^)]*)\)\s*(?::\s*\S+)?\s*\{""", re.MULTILINE),
    ],
    "python": [
        # def name(
        re.compile(r"""^(?:\s*)def\s+(\w+)\s*\(([^)]*)\)""", re.MULTILINE),
    ],
    "go": [
        # func name(
        re.compile(r"""^func\s+(\w+)\s*\(([^)]*)\)""", re.MULTILINE),
        # func (receiver) name(
        re.compile(r"""^func\s+\([^)]+\)\s+(\w+)\s*\(([^)]*)\)""", re.MULTILINE),
    ],
}

FUNCTION_PATTERNS["javascript"] = FUNCTION_PATTERNS["typescript"]

# File extensions → language mapping
EXTENSION_TO_LANGUAGE = {
    ".ts": "typescript",
    ".tsx": "typescript",
    ".js": "javascript",
    ".jsx": "javascript",
    ".mjs": "javascript",
    ".cjs": "javascript",
    ".py": "python",
    ".go": "go",
}

# Extensions for scanning by language
LANGUAGE_EXTENSIONS = {
    "typescript": [".ts", ".tsx"],
    "javascript": [".js", ".jsx", ".mjs", ".cjs"],
    "python": [".py"],
    "go": [".go"],
}


def detect_language(filepath):
    """Detect language from file extension."""
    _, ext = os.path.splitext(filepath)
    return EXTENSION_TO_LANGUAGE.get(ext)


def scan_source_files(source_root, languages=None):
    """Walk source_root and yield project-relative paths for matching languages.

    Args:
        source_root: Root directory to scan.
        languages: List of language names to include (e.g. ["typescript", "python"]).
                   If None, includes all supported languages.
    """
    if languages is None:
        languages = list(LANGUAGE_EXTENSIONS.keys())

    valid_exts = set()
    for lang in languages:
        for ext in LANGUAGE_EXTENSIONS.get(lang, []):
            valid_exts.add(ext)

    for dirpath, dirnames, filenames in os.walk(source_root):
        # Skip common non-source directories
        dirnames[:] = [
            d for d in dirnames
            if d not in ("node_modules", ".git", "__pycache__", ".venv", "venv",
                         "dist", "build", ".next", ".nuxt", "vendor")
        ]
        for fname in filenames:
            _, ext = os.path.splitext(fname)
            if ext in valid_exts:
                full = os.path.join(dirpath, fname)
                # Project-relative path: {source_root_basename}/{path_within_root}
                # e.g. source_root="src/" → "src/services/auth.ts"
                rel_from_root = os.path.relpath(full, source_root)
                project_rel = os.path.join(os.path.basename(source_root.rstrip("/").rstrip("\\")), rel_from_root)
                yield project_rel.replace("\\", "/"), full


def extract_imports(source_text, language):
    """Extract import strings from source text for the given language."""
    patterns = IMPORT_PATTERNS.get(language, [])
    imports = []
    for pat in patterns:
        for match in pat.finditer(source_text):
            if match.lastindex and match.lastindex >= 1:
                imports.append(match.group(1))

    # Go multiline imports: extract quoted strings from import (...) blocks
    if language == "go":
        block_pat = re.compile(r"""^import\s*\((.*?)\)""", re.MULTILINE | re.DOTALL)
        quote_pat = re.compile(r'"([^"]+)"')
        for block_match in block_pat.finditer(source_text):
            block_text = block_match.group(1)
            for q_match in quote_pat.finditer(block_text):
                imports.append(q_match.group(1))

    return imports


def extract_functions(source_text, language, filepath=None):
    """Extract function names, signatures, line ranges, and body hashes.

    For Python files, uses the ast module for accurate parsing.
    For other languages, uses regex patterns.

    Returns list of dicts:
      {name, signature, signature_hash, body_hash, line_range}
    """
    # Use Python ast for Python source files
    if language == "python" and filepath:
        return _extract_functions_python_ast(source_text)

    patterns = FUNCTION_PATTERNS.get(language, [])
    lines = source_text.split("\n")
    functions = []
    seen_keys = set()  # (name, start_line) to allow same-name in different classes

    for pat in patterns:
        for match in pat.finditer(source_text):
            name = match.group(1)
            params = match.group(2).strip() if match.lastindex >= 2 else ""

            # Skip common false positives
            if name in ("if", "for", "while", "switch", "catch", "return", "else",
                        "constructor", "get", "set"):
                continue

            # Find line number
            start_pos = match.start()
            start_line = source_text[:start_pos].count("\n") + 1

            # Deduplicate by (name, start_line) — allows same name in different classes
            key = (name, start_line)
            if key in seen_keys:
                continue
            seen_keys.add(key)

            # Extract function body (find matching braces)
            body, end_line = _extract_brace_body(lines, start_line - 1)

            signature = f"{name}({params})"
            sig_hash = compute_hash(signature, length=8)
            body_normalized = normalize_whitespace(body)
            body_hash = compute_hash(body_normalized, length=16)

            # Disambiguate same-name functions with line suffix
            display_name = name
            existing_names = [f["name"] for f in functions]
            if name in existing_names:
                display_name = f"{name}_L{start_line}"

            functions.append({
                "name": display_name,
                "signature": signature,
                "signature_hash": sig_hash,
                "body_hash": body_hash,
                "line_range": [start_line, end_line],
            })

    return functions


def _extract_functions_python_ast(source_text):
    """Use Python ast module to extract functions from Python source."""
    import ast

    functions = []
    try:
        tree = ast.parse(source_text)
    except SyntaxError:
        return functions

    lines = source_text.split("\n")

    # Collect function nodes and sort by line number for consistent output
    # (ast.walk uses BFS which does not guarantee source order)
    func_nodes = sorted(
        (node for node in ast.walk(tree)
         if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))),
        key=lambda n: n.lineno,
    )

    for node in func_nodes:
            name = node.name
            # Build signature from args
            args = []
            for arg in node.args.args:
                arg_str = arg.arg
                if arg.annotation:
                    try:
                        arg_str += f": {ast.unparse(arg.annotation)}"
                    except AttributeError:
                        # ast.unparse requires Python 3.9+; skip annotation
                        pass
                args.append(arg_str)
            params = ", ".join(args)

            start_line = node.lineno
            end_line = node.end_lineno or start_line

            # Extract body text
            body_lines = lines[start_line - 1:end_line]
            body = "\n".join(body_lines)

            signature = f"{name}({params})"
            sig_hash = compute_hash(signature, length=8)
            body_normalized = normalize_whitespace(body)
            body_hash = compute_hash(body_normalized, length=16)

            functions.append({
                "name": name,
                "signature": signature,
                "signature_hash": sig_hash,
                "body_hash": body_hash,
                "line_range": [start_line, end_line],
            })

    return functions


def _extract_brace_body(lines, start_idx):
    """Extract function body by matching braces, skipping braces inside strings.

    Tracks single-quote, double-quote, and backtick (template literal) strings
    to avoid counting braces that appear inside string literals.
    """
    depth = 0
    found_open = False
    body_lines = []

    for i in range(start_idx, len(lines)):
        line = lines[i]
        body_lines.append(line)

        in_string = None  # None, '"', "'", '`'
        j = 0
        while j < len(line):
            ch = line[j]

            # Handle escape sequences inside strings
            if in_string and ch == "\\" and j + 1 < len(line):
                j += 2  # skip escaped char
                continue

            # Toggle string state
            if ch in ('"', "'", "`"):
                if in_string is None:
                    in_string = ch
                elif in_string == ch:
                    in_string = None
                j += 1
                continue

            # Only count braces outside strings
            if in_string is None:
                if ch == "{":
                    depth += 1
                    found_open = True
                elif ch == "}":
                    depth -= 1

            j += 1

        if found_open and depth <= 0:
            return "\n".join(body_lines), i + 1

    # If no matching brace found, return what we have
    end = min(start_idx + 20, len(lines))
    return "\n".join(lines[start_idx:end]), end


def find_test_case_files(test_cases_dir):
    """Find all .md test case files in test_cases_dir (excluding _ prefixed files)."""
    results = []
    if not os.path.isdir(test_cases_dir):
        return results
    for dirpath, dirnames, filenames in os.walk(test_cases_dir):
        # Skip _archived and other _ directories
        dirnames[:] = [d for d in dirnames if not d.startswith("_")]
        for fname in filenames:
            if fname.endswith(".md") and not fname.startswith("_"):
                results.append(os.path.join(dirpath, fname))
    return results
