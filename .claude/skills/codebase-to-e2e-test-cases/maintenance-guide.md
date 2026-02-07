# Test Case Maintenance Guide

## Overview

Test cases rot when code changes and nobody updates them. This guide provides a systematic workflow to detect, analyze, and update impacted test cases using git integration and multi-level impact detection.

**Key improvement over simple grep-based detection:** This guide uses a 3-level detection algorithm that catches transitive dependencies, distinguishes behavioral changes from refactoring, and handles large change sets via chunked processing.

## Maintenance Triggers

Update test cases when ANY of these happen:

| Trigger              | Detection Method                   | Action                   |
| -------------------- | ---------------------------------- | ------------------------ |
| Code modified        | `git diff --name-only`             | Update linked test cases |
| New feature added    | `git log --diff-filter=A`          | Create new test cases    |
| Feature removed      | `git log --diff-filter=D`          | Archive test cases       |
| API contract changed | diff of route/endpoint files       | Update API test cases    |
| Bug fixed            | commit message contains "fix"      | Add regression test case |
| Dependency updated   | package.json/requirements.txt diff | Review integration tests |

## Metadata Files for Maintenance

Two metadata files support enhanced change detection. Both are **caches** — they can be regenerated entirely from source code.

### `_dependency-graph.yaml`

Maps import relationships between source files. Used for Level 2 (transitive) impact detection.

```yaml
# _dependency-graph.yaml
# Auto-generated from source code import analysis
# Regenerate: analyze all import/require/include statements in source files
generated_at: "2025-06-15"
source_root: "src/"

files:
  src/routes/users.ts:
    imports:
      - src/services/userService.ts
      - src/middleware/auth.ts
      - src/utils/validation.ts
    imported_by:
      - src/app.ts

  src/services/userService.ts:
    imports:
      - src/models/User.ts
      - src/utils/hash.ts
    imported_by:
      - src/routes/users.ts
      - src/routes/admin.ts

  src/models/User.ts:
    imports: []
    imported_by:
      - src/services/userService.ts
      - src/services/authService.ts
```

### `_fingerprints.yaml`

Stores function-level hashes for behavioral change detection. Used for Level 3 (behavioral) analysis.

```yaml
# _fingerprints.yaml
# Auto-generated from source code analysis
# Regenerate: parse each source file, extract function signatures and body hashes
generated_at: "2025-06-15"

files:
  src/services/userService.ts:
    functions:
      createUser:
        signature: "(data: CreateUserInput) => Promise<User>"
        signature_hash: "b5a6c7d8"
        body_hash: "9e8f7a6b5c4d3e2f"
        line_range: [15, 42]
      updateUser:
        signature: "(id: string, data: Partial<User>) => Promise<User>"
        signature_hash: "c3d4e5f6"
        body_hash: "1a2b3c4d5e6f7a8b"
        line_range: [44, 78]

  src/routes/users.ts:
    functions:
      createUserHandler:
        signature: "(req: Request, res: Response) => void"
        signature_hash: "f1e2d3c4"
        body_hash: "a1b2c3d4e5f6a7b8"
        line_range: [10, 35]
```

## Multi-Level Impact Detection Algorithm

### Overview

```
Level 1 (Direct):     changed file → test cases with that file in source_files
Level 2 (Transitive): changed file → files that import it → test cases for those files
Level 3 (Behavioral): compare function signature + body hash → classify severity
```

Each level adds precision. The algorithm gracefully degrades: no dependency graph → skip Level 2, no fingerprints → default to MEDIUM impact.

### Level 1: Direct Impact Detection

Find test cases that directly reference changed files.

```
INPUT:  changed_files[] from git diff
OUTPUT: directly_impacted[] = {test_case, changed_file, match_type}

FOR each changed_file in changed_files:
  # Search by source_files field
  matches = grep test-cases/ for source_files containing changed_file

  # Search by source_functions field (more precise)
  fn_matches = grep test-cases/ for source_functions[].file containing changed_file

  FOR each match:
    add to directly_impacted with match_type = "direct"
```

### Level 2: Transitive Impact Detection

Find test cases affected through import chains (max 2 hops to avoid false positives).

```
INPUT:  changed_files[], _dependency-graph.yaml
OUTPUT: transitively_impacted[] = {test_case, changed_file, via_file, hops}

IF _dependency-graph.yaml does not exist:
  SKIP Level 2 (log warning: "No dependency graph, skipping transitive detection")
  RETURN empty

FOR each changed_file in changed_files:
  # Hop 1: files that directly import the changed file
  hop1_files = dependency_graph[changed_file].imported_by

  # Hop 2: files that import hop1 files
  hop2_files = []
  FOR each hop1_file in hop1_files:
    hop2_files += dependency_graph[hop1_file].imported_by

  all_affected = hop1_files + hop2_files (deduplicated)

  FOR each affected_file in all_affected:
    # Check if affected_file appears in any test case's source_files or dependencies
    matches = grep test-cases/ for source_files or dependencies containing affected_file

    FOR each match:
      IF match NOT already in directly_impacted:
        hops = 1 if affected_file in hop1_files else 2
        add to transitively_impacted with via_file and hops
```

**Why limit to 2 hops?** Shared utilities (e.g., `utils/logger.ts`) are imported by many files. Going deeper creates noise — if a logger changes, you don't want to review every test case in the project.

### Level 3: Behavioral Change Classification

Determine whether changes are behavioral (needs test update) or cosmetic (safe to skip).

```
INPUT:  impacted_test_cases[], _fingerprints.yaml, git diff
OUTPUT: classified[] = {test_case, impact_level, reason}

IF _fingerprints.yaml does not exist:
  FOR each test_case in impacted_test_cases:
    classify as MEDIUM with reason "No fingerprints available, manual review needed"
  RETURN

FOR each test_case in impacted_test_cases:
  impact = NONE

  FOR each source_function in test_case.source_functions:
    old_fp = _fingerprints.yaml[source_function.file][source_function.function]
    new_fp = parse current source file and extract function fingerprint

    IF old_fp.signature_hash != new_fp.signature_hash:
      impact = max(impact, HIGH)
      reason = "Function signature changed: {function}"
    ELSE IF old_fp.body_hash != new_fp.body_hash:
      impact = max(impact, MEDIUM)
      reason = "Function body changed: {function}"
    ELSE:
      # Function unchanged — impact stays at current level

  IF test_case has NO source_functions (legacy test case):
    # Fallback: file-level detection
    IF any source_file in git diff:
      impact = MEDIUM
      reason = "File changed, no function-level data (legacy test case)"

  classify test_case with impact_level and reason
```

### Impact Level → Action Required

| Impact Level | Criteria                                             | Action                                         |
| ------------ | ---------------------------------------------------- | ---------------------------------------------- |
| **HIGH**     | Function signature changed, API contract changed     | Rewrite test steps and expected results         |
| **MEDIUM**   | Function body changed (same signature), no fingerprints | Review and update expected results           |
| **LOW**      | Only transitive dependency changed (2 hops away)     | Verify test cases still valid, no rewrite needed |
| **NONE**     | No behavioral change detected                        | No action needed, update content_hash only      |

## Chunked Processing Strategy

Large change sets can overwhelm a single agent context. Use chunked processing based on the number of impacted files.

### Thresholds

| Changed Files | Strategy         | Description                                        |
| ------------- | ---------------- | -------------------------------------------------- |
| < 15          | **Single pass**  | Process all impacted test cases in one batch        |
| 15 – 50       | **Module chunks** | Group by module/directory, process sequentially    |
| 50+           | **Parallel**     | Group by module, dispatch parallel agents           |

### Module-Based Chunking

Group changed files by their top-level module directory:

```
changed_files:
  src/auth/login.ts        → module: auth
  src/auth/session.ts      → module: auth
  src/payments/refund.ts   → module: payments
  src/payments/gateway.ts  → module: payments
  src/users/profile.ts     → module: users

chunks:
  - {module: auth, files: [login.ts, session.ts], test_cases: [TC-AUTH-*]}
  - {module: payments, files: [refund.ts, gateway.ts], test_cases: [TC-PAY-*]}
  - {module: users, files: [profile.ts], test_cases: [TC-USER-*]}
```

### Single Pass (< 15 files)

```
1. Run full 3-level detection
2. Read all impacted test cases
3. Read all changed source files
4. Update test cases in priority order (P0 first)
5. Update metadata files
```

### Sequential Chunks (15–50 files)

```
FOR each module_chunk:
  1. Run 3-level detection for chunk's files only
  2. Read impacted test cases for this module
  3. Read changed source files for this module
  4. Update test cases
  5. Report: "{module}: {N} updated, {M} created, {K} archived"

After all chunks:
  6. Update _dependency-graph.yaml
  7. Update _fingerprints.yaml
  8. Update _traceability.yaml
  9. Generate consolidated report
```

### Parallel Processing (50+ files)

```
1. Run Level 1 + Level 2 detection (global, before splitting)
2. Group impacted test cases by module
3. Dispatch parallel agents (one per module) using your platform's concurrency:
   Each agent:
     a. Receives: module's changed files + impacted test cases + relevant fingerprints
     b. Runs Level 3 classification
     c. Updates test cases for its module
     d. Returns: {updated: [], created: [], archived: [], new_fingerprints: {}}
4. Main agent collects results
5. Merge fingerprints and dependency graph updates
6. Update _traceability.yaml and _coverage-summary.md
7. Generate consolidated report
```

## Generating and Maintaining Metadata Files

### Generating `_dependency-graph.yaml`

Analyze import statements in all source files:

```
1. List all source files (*.ts, *.tsx, *.js, *.py, *.go, *.java, etc.)
2. For each file, extract import/require/include statements
3. Resolve relative paths to project-relative paths
4. Build bidirectional graph (imports + imported_by)
5. Write to test-cases/_dependency-graph.yaml
```

Language-specific import patterns:
- **TypeScript/JavaScript:** `import ... from '...'`, `require('...')`
- **Python:** `import ...`, `from ... import ...`
- **Go:** `import "..."`
- **Java:** `import ...;`

**When to regenerate:**
- After generating test cases for a new project (first time)
- When file structure changes significantly (new modules, major refactoring)
- Periodically (e.g., monthly) to catch drift

### Generating `_fingerprints.yaml`

Parse source files and extract function-level data:

```
1. For each source file referenced in test cases:
   a. Parse the file to identify functions/methods
   b. For each function:
      - Extract signature (name + parameters + return type)
      - Compute signature_hash = first 8 chars of SHA-256(signature)
      - Compute body_hash = first 16 chars of SHA-256(function body, whitespace-normalized)
      - Record line range [start, end]
   c. Write to _fingerprints.yaml
```

**When to update:**
- After each maintenance pass (update fingerprints for changed functions)
- After generating new test cases (add fingerprints for new source functions)
- Content_hash in test cases should match current fingerprints

### Keeping Metadata in Sync

After every maintenance pass:

```
1. Update _fingerprints.yaml with new hashes for changed functions
2. Update _dependency-graph.yaml if imports changed
3. Update content_hash in each updated test case's frontmatter
4. Update impact_level in each reviewed test case's frontmatter
5. Update modified_date
```

## Git-Based Impact Analysis

### Step 1: Identify Changed Files

```bash
# Changes since last test case update
git diff --name-only HEAD~{N}

# Changes between branches
git diff --name-only main...feature-branch

# Changes in specific timeframe
git log --since="2025-01-01" --name-only --pretty=format:""

# Only source code changes (exclude tests, docs, config)
git diff --name-only HEAD~1 -- '*.ts' '*.tsx' '*.js' '*.py' '*.go' '*.java'
```

### Step 2: Run Multi-Level Detection

Apply the 3-level algorithm described above:
1. Level 1: Direct file matching
2. Level 2: Transitive dependency lookup (if `_dependency-graph.yaml` exists)
3. Level 3: Behavioral classification (if `_fingerprints.yaml` exists)

### Step 3: Update Workflow

```
For each impacted test case (ordered by impact_level HIGH → LOW):
  1. Read the current test case
  2. Read the changed source code (new version)
  3. Determine what changed in behavior
  4. Update test case fields:
     - steps (if flow changed)
     - expected_results (if output changed)
     - preconditions (if setup requirements changed)
     - test_data (if valid inputs changed)
     - source_files (if files renamed/moved)
     - source_functions (if functions added/removed/renamed)
  5. Bump version field (e.g., "1.0" → "1.1")
  6. Update modified_date
  7. Update content_hash with new hash
  8. Update impact_level
  9. Validate against schema
```

### Step 4: Handle New Features

When `git diff` shows new files or functions:

1. **Analyze** the new code following SKILL.md Phase 1-2
2. **Classify** testable behaviors
3. **Generate** test cases using template (include `source_functions` and `dependencies`)
4. **Assign IDs** continuing from the module's last number
5. **Update** `_traceability.yaml` with new mappings
6. **Update** `_fingerprints.yaml` with new function hashes
7. **Update** `_dependency-graph.yaml` if new imports exist
8. **Update** `_coverage-summary.md`

### Step 5: Archive Obsolete Test Cases

When features are removed:

```bash
# Create archive directory
mkdir -p test-cases/_archived/

# Move obsolete test cases
mv test-cases/feature/TC-FEAT-001.md test-cases/_archived/

# Add archive note to frontmatter
# archived: true
# archived_date: "2025-06-15"
# archived_reason: "Feature removed in v3.0"
```

## Post-Maintenance Verification

Run this checklist after every maintenance pass:

```
[ ] All HIGH impact test cases have been reviewed and updated
[ ] All MEDIUM impact test cases have been reviewed
[ ] No test case references deleted source files
[ ] source_functions entries match current function signatures
[ ] content_hash is updated for all reviewed test cases
[ ] impact_level is set for all reviewed test cases
[ ] _fingerprints.yaml reflects current function hashes
[ ] _dependency-graph.yaml is up to date (if imports changed)
[ ] Every source file in _traceability.yaml exists on disk
[ ] Every test case ID in _traceability.yaml has a matching .md file
[ ] Every test case .md file is listed in _traceability.yaml
[ ] No duplicate test case IDs across modules
[ ] _coverage-summary.md totals match actual file count
[ ] New test cases created for new features/functions
[ ] Archived test cases moved to _archived/ with reason
```

## Practical Workflow for Agents

### Workflow A: Small Change Set (< 15 impacted files)

```
1. Run: git diff --name-only {base}...{head}
2. Load _dependency-graph.yaml and _fingerprints.yaml (if they exist)
3. Run 3-level detection:
   a. Level 1: grep test-cases/ for source_files matching changed files
   b. Level 2: lookup imported_by in dependency graph → grep for those files too
   c. Level 3: compare fingerprints → classify each impacted test case
4. Sort impacted test cases by impact_level (HIGH first)
5. For each impacted test case:
   a. Read the test case
   b. Read the changed source code
   c. Determine behavior change
   d. Update test case (steps, expected results, frontmatter)
   e. Update content_hash and impact_level
6. For each NEW file:
   a. Analyze and generate test cases (follow SKILL.md workflow)
   b. Include source_functions and dependencies in frontmatter
7. For each DELETED file:
   a. Archive linked test cases
8. Update metadata: _fingerprints.yaml, _dependency-graph.yaml, _traceability.yaml
9. Update _coverage-summary.md
10. Run post-maintenance verification checklist
11. Report: {N} updated, {M} created, {K} archived, {J} skipped (no behavioral change)
```

### Workflow B: Large Change Set (15+ impacted files)

```
1. Run: git diff --name-only {base}...{head}
2. Load _dependency-graph.yaml and _fingerprints.yaml
3. Run Level 1 + Level 2 detection (global)
4. Group all impacted files and test cases by module
5. Assess total scope:
   - 15-50 files: process modules sequentially (Workflow B1)
   - 50+ files: dispatch sub-agents per module (Workflow B2)

--- Workflow B1: Sequential Module Processing ---
6. FOR each module (ordered by most HIGH-impact test cases first):
   a. Run Level 3 classification for this module's test cases
   b. Update test cases in priority order
   c. Generate new test cases for new files in this module
   d. Archive test cases for deleted files
   e. Collect module results

--- Workflow B2: Parallel Agent Processing ---
6. FOR each module, dispatch parallel agent with:
   - Module's changed files
   - Module's impacted test cases
   - Relevant portion of _fingerprints.yaml
   - Instructions: run Level 3, update test cases, return results
7. Collect results from all agents

--- Both B1 and B2 continue here ---
8. Merge all updates to metadata files
9. Update _traceability.yaml and _coverage-summary.md
10. Run post-maintenance verification checklist
11. Report consolidated results per module
```

## Traceability Matrix Maintenance

### When to Update `_traceability.yaml`

- New test case created → add to module's test_cases list
- Test case archived → remove from list, add to coverage_notes
- Source file renamed → update source_files paths
- New module added → add new module block
- Coverage gap identified → add to coverage_notes

## Change Log

Maintain a `_changelog.md` file in the test cases directory to track all maintenance updates:

```markdown
# Test Case Changelog

## [2025-06-15] - Sprint 42 Code Changes

### Detection Summary
- Method: 3-level detection (direct + transitive + behavioral)
- Changed files: 12
- Impacted test cases: 8 (3 HIGH, 3 MEDIUM, 2 LOW)

### Updated
- TC-AUTH-001: Updated steps for new OAuth2 flow (v1.0 → v1.1) [HIGH]
- TC-AUTH-003: Updated expected error message (v1.0 → v1.1) [MEDIUM]

### Created
- TC-AUTH-010: MFA enrollment flow
- TC-AUTH-011: MFA verification

### Archived
- TC-AUTH-007: Legacy password reset (replaced by TC-AUTH-010)

### Skipped (No Behavioral Change)
- TC-AUTH-002: Refactoring only, signature unchanged [LOW]
- TC-AUTH-004: Transitive dependency, no direct impact [LOW]
```

## Tips for Effective Maintenance

1. **Run impact analysis after every PR merge** — don't let test cases go stale
2. **Include test case updates in the same PR** as code changes when possible
3. **Review coverage summary monthly** — identify growing gaps early
4. **Archive, don't delete** — archived test cases serve as historical reference
5. **Version test cases** — track evolution alongside code versions
6. **Generate metadata files early** — `_dependency-graph.yaml` and `_fingerprints.yaml` pay for themselves on the second maintenance pass
7. **Start with Level 1 detection** — Level 2 and 3 add value incrementally; don't block on generating metadata
8. **Use chunked processing for large PRs** — never try to process 50+ files in a single agent context
9. **Use the Python scripts** — `generate_metadata.py` and `detect_impact.py` automate metadata generation and impact detection so agents can focus on updating test cases

## Script Usage

Python scripts in `scripts/` automate the metadata generation and impact detection steps of the maintenance workflow.

### Prerequisites

- Python 3.8+ (see SKILL.md Phase 1 for setup)
- Virtual environment with PyYAML installed (`bash setup_env.sh`)
- All scripts must run inside the virtual environment (`source .venv/bin/activate`)

### Script 1: `generate_metadata.py` — Generate Metadata Files

Scans source code to produce `_dependency-graph.yaml` and `_fingerprints.yaml`.

```bash
# Basic usage — scan src/ and output to test-cases/
python scripts/generate_metadata.py --source-root src/ --test-cases-dir test-cases/

# Scan only TypeScript and Python files
python scripts/generate_metadata.py --source-root src/ --test-cases-dir test-cases/ --languages ts,py

# Generate only dependency graph (faster)
python scripts/generate_metadata.py --source-root src/ --test-cases-dir test-cases/ --only graph

# Generate only fingerprints
python scripts/generate_metadata.py --source-root src/ --test-cases-dir test-cases/ --only fingerprints
```

**Arguments:**

| Argument | Required | Description |
|---|---|---|
| `--source-root` | Yes | Root directory of source code (e.g., `src/`) |
| `--test-cases-dir` | Yes | Output directory for metadata files |
| `--languages` | No | Comma-separated: `ts`, `py`, `go`, `js` (default: all) |
| `--only` | No | `graph` or `fingerprints` — generate only one type |

**Output files:**

- `test-cases/_dependency-graph.yaml` — bidirectional import graph
- `test-cases/_fingerprints.yaml` — function signature + body hashes

**Supported languages:**

| Language | Import Patterns | Function Patterns |
|---|---|---|
| TypeScript/JavaScript | `import from`, `require()`, dynamic `import()` | `function`, `const = (`, class methods |
| Python | `import`, `from...import` | `def` (uses `ast` module for accuracy) |
| Go | `import "..."` | `func`, `func (receiver)` |

### Script 2: `detect_impact.py` — Run 3-Level Impact Detection

Identifies which test cases are affected by code changes.

```bash
# With explicit changed files
python scripts/detect_impact.py --test-cases-dir test-cases/ --changed-files src/auth/login.ts src/models/User.ts

# With git diff reference
python scripts/detect_impact.py --test-cases-dir test-cases/ --git-diff HEAD~1

# Compare against branch
python scripts/detect_impact.py --test-cases-dir test-cases/ --git-diff main

# Enable full Level 3 (re-parse source for current fingerprints)
python scripts/detect_impact.py --test-cases-dir test-cases/ --git-diff HEAD~1 --source-root src/

# Output to file
python scripts/detect_impact.py --test-cases-dir test-cases/ --git-diff HEAD~3 --output report.yaml
```

**Arguments:**

| Argument | Required | Description |
|---|---|---|
| `--test-cases-dir` | Yes | Directory containing test case `.md` files |
| `--changed-files` | One of these | Explicit list of changed file paths |
| `--git-diff` | One of these | Git ref to diff against (e.g., `HEAD~1`, `main`) |
| `--source-root` | No | Source root for re-parsing (enables full Level 3) |
| `--output` | No | Output file path (default: stdout) |

**Output format (YAML):**

```yaml
detection_summary:
  total_changed_files: 5
  total_impacted_test_cases: 8
  by_impact: {high: 2, medium: 3, low: 2, none: 1}

impacted_test_cases:
  - test_case: TC-AUTH-001
    file: authentication/TC-AUTH-001.md
    impact_level: high
    reason: "Function signature changed: authenticateUser"
    detection_level: 1  # Level 1 direct match, Level 3 classified as high
    changed_files: [src/auth/login.ts]

  - test_case: TC-USER-003
    file: users/TC-USER-003.md
    impact_level: medium
    reason: "Transitive dependency changed: src/models/User.ts (1 hop via src/services/userService.ts)"
    detection_level: 2
    changed_files: [src/models/User.ts]
    via_file: src/services/userService.ts
    hops: 1
```

**Staleness detection:**

When using `--git-diff`, the script compares metadata `generated_at` date against the git commit date (via `git log -1 --format=%ci`). If metadata is older than the commit being compared, it warns:

```
WARNING: _fingerprints.yaml is stale (generated: 2025-05-01, comparing against commit from: 2025-06-15).
Consider regenerating with generate_metadata.py.
```

**Graceful degradation:**

| Condition | Behavior |
|---|---|
| No `_dependency-graph.yaml` | Skips Level 2 (transitive), runs Level 1 + Level 3 only |
| No `_fingerprints.yaml` | Level 3 defaults all impacts to MEDIUM |
| No `--source-root` | Level 3 uses stored hashes only (no re-parsing) |
| No test cases found | Outputs empty report |
| Stale metadata | Warns to stderr, continues with existing data |

### Practical Workflow Integration

```bash
# Step 1: Generate metadata (first time or after major refactor)
python scripts/generate_metadata.py --source-root src/ --test-cases-dir test-cases/

# Step 2: After code changes, detect impact
python scripts/detect_impact.py --test-cases-dir test-cases/ --git-diff HEAD~1 --source-root src/ --output impact-report.yaml

# Step 3: Agent reads impact-report.yaml and updates test cases by priority (HIGH first)

# Step 4: After updates, regenerate fingerprints to capture new state
python scripts/generate_metadata.py --source-root src/ --test-cases-dir test-cases/ --only fingerprints
```

### Shared Module: `tc_utils.py`

Contains shared utilities used by both scripts:

- `parse_frontmatter(md_file)` — extract YAML frontmatter from .md files
- `compute_hash(content, length)` — SHA-256 truncated to N hex chars
- `normalize_whitespace(text)` — strip comments, collapse whitespace for hashing
- `load_yaml(path)` / `write_yaml(path, data)` — YAML I/O (via PyYAML)
- `resolve_import_path(import_str, current_file, source_root)` — resolve relative imports
- `scan_source_files(source_root, languages)` — walk directory tree with language filtering
- `extract_imports(source_text, language)` — regex-based import extraction
- `extract_functions(source_text, language)` — function extraction (regex or Python ast)

### Test Suite: `test_tc_scripts.py`

Verifies correct behavior of all scripts. Run after modifying any script:

```bash
source .venv/bin/activate
python scripts/test_tc_scripts.py -v
```

Covers: hashing, YAML I/O, import extraction (TS/Py/Go), function extraction, brace body parsing, frontmatter parsing, and all 3 levels of impact detection.
