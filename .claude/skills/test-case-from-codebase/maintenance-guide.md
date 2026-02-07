# Test Case Maintenance Guide

## Overview

Test cases rot when code changes and nobody updates them. This guide provides a systematic workflow to detect, analyze, and update impacted test cases using git integration.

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

### Step 2: Map Changes to Test Cases

For each changed file, find linked test cases:

```bash
# Search test cases that reference a changed file
grep -rl "src/auth/login.ts" test-cases/

# Search by module
grep -rl "suite: authentication" test-cases/

# Find all test cases for a specific source file
grep -l "changed-file-name" test-cases/**/*.md
```

### Step 3: Classify Impact

| Impact Level | Criteria                                                                 | Action Required                                               |
| ------------ | ------------------------------------------------------------------------ | ------------------------------------------------------------- |
| **HIGH**     | Function signature changed, API contract changed, business rule modified | Rewrite test steps and expected results                       |
| **MEDIUM**   | Internal logic changed (same inputs/outputs), error message changed      | Review and update expected results                            |
| **LOW**      | Refactoring (same behavior), code style changes, comments                | Verify test cases still valid, update source_files if renamed |
| **NONE**     | Documentation changes, non-functional changes                            | No action needed                                              |

### Step 4: Update Workflow

```
For each impacted test case:
  1. Read the current test case
  2. Read the changed source code (new version)
  3. Determine what changed in behavior
  4. Update test case fields:
     - steps (if flow changed)
     - expected_results (if output changed)
     - preconditions (if setup requirements changed)
     - test_data (if valid inputs changed)
     - source_files (if files renamed/moved)
  5. Bump version field (e.g., "1.0" → "1.1")
  6. Update modified_date
  7. Validate against schema
```

### Step 5: Handle New Features

When `git diff` shows new files or functions:

1. **Analyze** the new code following SKILL.md Phase 1-2
2. **Classify** testable behaviors
3. **Generate** test cases using template
4. **Assign IDs** continuing from the module's last number
5. **Update** `_traceability.yaml` with new mappings
6. **Update** `_coverage-summary.md`

### Step 6: Archive Obsolete Test Cases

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

## Traceability Matrix Maintenance

### When to Update `_traceability.yaml`

- New test case created → add to module's test_cases list
- Test case archived → remove from list, add to coverage_notes
- Source file renamed → update source_files paths
- New module added → add new module block
- Coverage gap identified → add to coverage_notes

### Automated Consistency Check

Run this checklist periodically:

```
[ ] Every source file in _traceability.yaml exists on disk
[ ] Every test case ID in _traceability.yaml has a matching .md file
[ ] Every test case .md file is listed in _traceability.yaml
[ ] No duplicate test case IDs across modules
[ ] Coverage notes are current
[ ] _coverage-summary.md totals match actual file count
```

## Practical Workflow for Agents

When an agent receives a maintenance request:

```
1. Run: git diff --name-only {base}...{head}
2. For each changed file:
   a. Grep test-cases/ for source_files referencing it
   b. Read the changed source code
   c. Read linked test cases
   d. Determine if behavior changed
   e. Update test cases if needed
3. For each NEW file:
   a. Analyze and generate test cases (follow SKILL.md workflow)
4. For each DELETED file:
   a. Archive linked test cases
5. Update _traceability.yaml
6. Update _coverage-summary.md
7. Report: {N} updated, {M} created, {K} archived
```

## Change Log Template

Optionally maintain a changelog for test case updates:

```markdown
# Test Case Changelog

## [2025-06-15] - Sprint 42 Code Changes

### Updated

- TC-AUTH-001: Updated steps for new OAuth2 flow (v1.0 → v1.1)
- TC-AUTH-003: Updated expected error message (v1.0 → v1.1)

### Created

- TC-AUTH-010: MFA enrollment flow
- TC-AUTH-011: MFA verification

### Archived

- TC-AUTH-007: Legacy password reset (replaced by TC-AUTH-010)

### Impact Analysis

- Changed files: src/auth/oauth.ts, src/auth/mfa.ts
- Impacted test cases: 5 (3 updated, 2 new)
- Coverage change: +2 net test cases
```

## Tips for Effective Maintenance

1. **Run impact analysis after every PR merge** — don't let test cases go stale
2. **Include test case updates in the same PR** as code changes when possible
3. **Review coverage summary monthly** — identify growing gaps early
4. **Archive, don't delete** — archived test cases serve as historical reference
5. **Version test cases** — track evolution alongside code versions
6. **Automate where possible** — use git hooks or CI steps to flag impacted test cases
