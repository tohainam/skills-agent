---
name: test-case-from-codebase
description: PROACTIVE — Use after completing a new feature, finishing a bug fix, or merging a PR to generate test case documentation for changed code. Use when reviewing a codebase that lacks test coverage documentation. Also use when explicitly asked to generate test cases, write test specifications, create QA documentation, build test suites, write manual test plans, or analyze code for testable behaviors. Use when test cases are outdated after code changes, need traceability between requirements and tests, or need git-based impact analysis on existing test cases.
---

# Test Case From Codebase

## Overview

Read codebase, generate structured test cases, maintain them when code changes.

**Core principle:** Test cases document WHAT the system should do, not HOW it's implemented. Every test case must be traceable to source code and verifiable by both humans and AI agents.

**This skill generates test case DOCUMENTATION (specifications), not executable test code.**

## When to Use

**Use for:**

- New project needs test case documentation
- Existing codebase has no structured test cases
- Code changed and test cases need updating
- QA team needs detailed manual test specifications
- Need traceability between requirements and test coverage
- Onboarding — new team members need to understand system behavior

**Don't use for:**

- Writing executable unit/integration tests (use test-driven development approach)
- One-off bug verification (use systematic debugging approach)
- Performance benchmarking

## Quick Reference

| Action                     | Command/Approach                                       |
| -------------------------- | ------------------------------------------------------ |
| **Generate from codebase** | Analyze → Classify → Prioritize → Generate             |
| **Update on changes**      | 3-level detection → Impact classify → Update affected  |
| **Organize**               | `test-cases/{module}/{TC-MODULE-NNN}.md`               |
| **Validate format**        | Check against `test-case-schema.yaml`                  |
| **Track coverage**         | Maintain `_traceability.yaml`                          |
| **Track dependencies**     | Maintain `_dependency-graph.yaml`, `_fingerprints.yaml`|

## Core Workflow

```dot
digraph tc_workflow {
    rankdir=TB;
    analyze [label="1. ANALYZE\nRead codebase structure", shape=box, style=filled, fillcolor="#e8f4fd"];
    classify [label="2. CLASSIFY\nIdentify testable units", shape=box, style=filled, fillcolor="#e8f4fd"];
    prioritize [label="3. PRIORITIZE\nRisk-based ordering", shape=box, style=filled, fillcolor="#e8f4fd"];
    generate [label="4. GENERATE\nWrite test cases", shape=box, style=filled, fillcolor="#ccffcc"];
    review [label="5. REVIEW\nValidate & organize", shape=box, style=filled, fillcolor="#ccffcc"];
    maintain [label="6. MAINTAIN\nUpdate on changes", shape=box, style=filled, fillcolor="#ffffcc"];

    analyze -> classify -> prioritize -> generate -> review;
    review -> maintain [label="ongoing"];
    maintain -> classify [label="code\nchanged"];
}
```

### Phase 1: ANALYZE — Read Codebase

**Goal:** Understand project structure, tech stack, and architecture.

1. **Identify project type and stack:**

   ```
   - Language(s) and framework(s)
   - Project structure (monorepo, microservices, monolith)
   - Entry points (API routes, UI pages, CLI commands)
   - Configuration files (package.json, requirements.txt, go.mod, etc.)
   ```

2. **Map architecture layers:**

   ```
   - API/Controller layer → endpoint handlers
   - Service/Business logic layer → core functions
   - Data/Repository layer → database operations
   - Integration layer → external APIs, third-party services
   - UI layer → user-facing components
   ```

3. **Identify existing tests:**
   ```
   - Check for test directories (tests/, __tests__/, spec/, test/)
   - Note testing framework (Jest, pytest, JUnit, Go test, etc.)
   - Assess coverage gaps
   ```

### Phase 2: CLASSIFY — Identify Testable Units

For each module/file, identify:

| Category               | What to Test                            | Example                                 |
| ---------------------- | --------------------------------------- | --------------------------------------- |
| **Functions/Methods**  | Public API, input/output contracts      | `createUser(data) → User`               |
| **API Endpoints**      | Request/response, status codes, auth    | `POST /api/users → 201`                 |
| **Business Rules**     | Validation, calculations, workflows     | "Discount applies when total > $100"    |
| **Data Operations**    | CRUD, transactions, constraints         | "Cannot delete user with active orders" |
| **Error Handling**     | Edge cases, invalid input, failures     | "Returns 400 for invalid email format"  |
| **Integration Points** | External APIs, file system, queues      | "Retry on payment gateway timeout"      |
| **Security**           | Auth, authorization, input sanitization | "Non-admin cannot access /admin routes" |
| **State Transitions**  | Workflows, status changes               | "Order: pending → paid → shipped"       |

### Phase 3: PRIORITIZE — Risk-Based Ordering

Assign priority based on **business impact** and **failure likelihood**:

| Priority          | Criteria                                     | Example                                    |
| ----------------- | -------------------------------------------- | ------------------------------------------ |
| **P0 (Critical)** | Core business flow, data integrity, security | Authentication, payment processing         |
| **P1 (High)**     | Major features, frequent user paths          | Search, user registration, CRUD operations |
| **P2 (Medium)**   | Supporting features, less common paths       | Profile settings, notifications            |
| **P3 (Low)**      | Edge cases, cosmetic, rare scenarios         | Timezone handling, pagination edge cases   |

**Prioritize test case creation in P0 → P1 → P2 → P3 order.**

### Phase 4: GENERATE — Write Test Cases

Use the standard template format (see `test-case-template.md` in this directory).

**CRITICAL RULES for writing test cases:**

1. **One test case = one behavior.** Don't combine multiple validations.
2. **Steps must be actionable.** Use imperative mood: "Click", "Enter", "Send", "Verify".
3. **Expected results must be verifiable.** Specific values, not "it should work".
4. **Include test data.** Exact inputs, not placeholders.
5. **State preconditions explicitly.** Don't assume.

**Generating from source code:**

For each function/endpoint, generate test cases covering:

```
HAPPY PATH:
- Normal input → expected output
- Multiple valid inputs (boundary values)

ERROR PATHS:
- Invalid input → proper error message
- Missing required fields → validation error
- Unauthorized access → 401/403 response

EDGE CASES:
- Empty input, null values
- Maximum/minimum values
- Special characters, Unicode
- Concurrent operations
- Large datasets

SECURITY:
- SQL injection attempts
- XSS payloads
- CSRF protection
- Rate limiting
```

**Test Case ID Convention:**

```
TC-{MODULE}-{NUMBER}

MODULE = short uppercase identifier (AUTH, PAY, USER, CART, etc.)
NUMBER = 3-digit sequential (001, 002, 003)

Examples:
  TC-AUTH-001  (first auth test case)
  TC-PAY-015  (15th payment test case)
  TC-API-003  (3rd API test case)
```

### Phase 5: REVIEW — Validate & Organize

**File organization:**

```
test-cases/
  authentication/
    TC-AUTH-001-successful-login.md
    TC-AUTH-002-invalid-password.md
    TC-AUTH-003-account-lockout.md
  payments/
    TC-PAY-001-process-credit-card.md
    TC-PAY-002-refund-processing.md
  users/
    TC-USER-001-create-user.md
  _traceability.yaml
  _dependency-graph.yaml   # import relationships between source files (for Level 2 detection)
  _fingerprints.yaml       # function signature + body hashes (for Level 3 detection)
  _suite-config.yaml
  _coverage-summary.md
```

**Validation checklist per test case:**

- [ ] ID follows `TC-{MODULE}-{NNN}` format
- [ ] Title is descriptive and unique
- [ ] All required YAML fields present
- [ ] Steps are numbered and actionable
- [ ] Expected results are specific and verifiable
- [ ] Preconditions are stated
- [ ] Source files are linked
- [ ] `source_functions` included with valid signature hashes (recommended)
- [ ] `dependencies` listed for transitive detection (if applicable)
- [ ] Priority is assigned
- [ ] Tags are relevant

### Phase 6: MAINTAIN — Update on Changes

See `maintenance-guide.md` in this directory for the full maintenance workflow.

**Multi-level impact detection** replaces simple grep-based detection:

```
Level 1 (Direct):     changed file → test cases with that file in source_files
Level 2 (Transitive): changed file → files that import it → test cases for those files
Level 3 (Behavioral): compare function signature + body hash → classify severity
```

Level 2 requires `_dependency-graph.yaml`. Level 3 requires `_fingerprints.yaml`. Without these metadata files, the algorithm gracefully degrades to Level 1 only (backward compatible).

**Quick maintenance flow:**

```bash
# 1. Detect changed files
git diff --name-only HEAD~1

# 2. Run multi-level detection (see maintenance-guide.md)
#    Level 1: grep test-cases/ for source_files matching changed files
#    Level 2: check _dependency-graph.yaml for transitive imports
#    Level 3: compare _fingerprints.yaml to classify impact severity

# 3. Update test cases ordered by impact (HIGH → MEDIUM → LOW)
# 4. Create new test cases for new features (include source_functions)
# 5. Archive obsolete test cases
# 6. Update metadata: _fingerprints.yaml, _dependency-graph.yaml
```

**Chunked processing** for large change sets (15+ files): group by module and process sequentially. For 50+ files, dispatch sub-agents per module. See `maintenance-guide.md` for details.

## Test Case Format

Each test case is a **Markdown file with YAML frontmatter**. This format is:

- Readable by all AI agents (Claude, Codex, Gemini, Copilot)
- Renderable on GitHub/GitLab/Bitbucket
- Version-control friendly (clean git diffs)
- Parseable programmatically via YAML frontmatter parsers

**Minimal test case structure:**

```markdown
---
id: TC-AUTH-001
title: Verify successful login with valid credentials
suite: authentication
type: integration
priority: P0
tags: [smoke, regression, happy-path]
preconditions:
  - User account "testuser" exists and is active
source_files:
  - src/auth/login.ts
  - src/auth/session.ts
source_functions:
  - file: src/auth/login.ts
    function: authenticateUser
    signature_hash: "a1b2c3d4"
  - file: src/auth/session.ts
    function: createSession
    signature_hash: "e5f6a7b8"
dependencies:
  - src/models/User.ts
  - src/utils/jwt.ts
---

## Description

Brief explanation of what this test validates and why it matters.

## Steps

1. [Action step with specific data]
2. [Next action step]
3. [Verification step]

## Expected Results

- [Specific, verifiable outcome 1]
- [Specific, verifiable outcome 2]
```

See `test-case-template.md` for the full template with all fields.
See `test-case-schema.yaml` for validation schema.

## Traceability & Metadata Files

### `_traceability.yaml` — Source ↔ Test Case mapping

```yaml
# _traceability.yaml
modules:
  authentication:
    source_files:
      - src/auth/login.ts
      - src/auth/session.ts
      - src/auth/middleware.ts
    test_cases:
      - TC-AUTH-001
      - TC-AUTH-002
      - TC-AUTH-003
    coverage_notes: "Password reset flow not yet covered"

  payments:
    source_files:
      - src/payments/processor.ts
      - src/payments/refund.ts
    test_cases:
      - TC-PAY-001
      - TC-PAY-002
    coverage_notes: "Subscription billing needs test cases"
```

### `_dependency-graph.yaml` — Import relationships (for Level 2 detection)

Maps which files import which other files. Used by the maintenance workflow to detect transitive impacts (e.g., if `User.ts` changes, test cases for `userService.ts` which imports it are also flagged). See `maintenance-guide.md` for format and generation instructions.

### `_fingerprints.yaml` — Function hashes (for Level 3 detection)

Stores function signature hashes and body hashes for each source file referenced by test cases. Used to classify changes as behavioral (HIGH/MEDIUM) vs. cosmetic (LOW/NONE). See `maintenance-guide.md` for format and generation instructions.

**Both metadata files are caches** — they can be regenerated entirely from source code at any time.

## Multi-Agent Compatibility

This skill and its output format work with:

| Agent              | How to Use                                                                            |
| ------------------ | ------------------------------------------------------------------------------------- |
| **Claude Code**    | Invoke this skill directly. Read/write test case files.                               |
| **OpenAI Codex**   | Provide test case template + instruction in prompt. Codex reads Markdown natively.    |
| **Google Gemini**  | Same approach — Markdown + YAML is universally understood.                            |
| **GitHub Copilot** | Copilot can read test case files in workspace and generate matching executable tests. |
| **Any LLM Agent**  | The Markdown + YAML format is the most universally readable by all LLMs.              |

**Cross-agent instruction template:**

```
Read the test cases in test-cases/ directory.
Each .md file contains a test case with YAML frontmatter (id, title, suite, type, priority, steps).
Generate executable test code that implements each test case.
Follow the steps exactly as documented.
Use the project's existing test framework.
```

## Coverage Summary Template

After generating test cases, create a `_coverage-summary.md`:

```markdown
# Test Coverage Summary

| Module    | P0     | P1     | P2     | P3    | Total  | Gaps           |
| --------- | ------ | ------ | ------ | ----- | ------ | -------------- |
| Auth      | 5      | 8      | 3      | 2     | 18     | Password reset |
| Pay       | 4      | 6      | 4      | 1     | 15     | Subscription   |
| User      | 3      | 5      | 7      | 3     | 18     | None           |
| **Total** | **12** | **19** | **14** | **6** | **51** |                |

Generated: {date}
Last updated: {date}
```

## Common Mistakes

| Mistake                               | Fix                                      |
| ------------------------------------- | ---------------------------------------- |
| Steps say "it should work"            | Write specific expected values           |
| Combining multiple checks in one test | Split into separate test cases           |
| Missing preconditions                 | State every assumption explicitly        |
| No test data provided                 | Include exact input values               |
| Testing implementation not behavior   | Focus on WHAT, not HOW                   |
| Skipping error paths                  | Always cover invalid inputs and failures |
| No traceability                       | Link every test case to source files     |
| Stale test cases                      | Run maintenance workflow on code changes |

## Red Flags — STOP and Fix

- Test case has no expected results
- Steps are vague ("test the feature")
- No source files linked
- Priority not assigned
- Test case tests internal implementation details
- Duplicate test cases covering same behavior
- Test data references "use any value"
