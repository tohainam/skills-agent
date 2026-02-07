---
name: test-case-from-codebase
description: "Use after completing a feature, fixing a bug, or merging a PR to generate or update E2E test case documentation. Use when codebase has no structured test specifications, test cases are stale after code changes, or need git-based impact analysis on existing test cases. Use when asked to create QA test plans, build test suites, analyze testable behaviors, or establish requirements-to-test traceability. Output format: Markdown + YAML frontmatter with AAA pattern."
---

# Test Case From Codebase

## Overview

Read codebase, generate structured E2E test case documentation, maintain them when code changes.

**Core principle:** Test cases document WHAT the system should do from an end-user perspective, not HOW it's implemented. Every test case must be traceable to source code and verifiable by both humans and AI agents.

**This skill generates test case DOCUMENTATION (specifications), not executable test code.**

**Focus:** End-to-End (E2E) test cases that validate complete user journeys and workflows using the Arrange-Act-Assert (AAA) pattern.

## When to Use

**Use for:**

- New project needs E2E test case documentation
- Existing codebase has no structured test cases for user workflows
- Code changed and test cases need updating
- QA team needs detailed manual test specifications for user journeys
- Need traceability between requirements and test coverage
- Onboarding — new team members need to understand user flows and system behavior

**Don't use for:**

- Writing executable unit/integration tests (use test-driven development approach)
- One-off bug verification (use systematic debugging approach)
- Performance benchmarking
- Low-level API or unit test documentation (this skill focuses on E2E user flows)

## Quick Reference

| Action                     | Command/Approach                                        |
| -------------------------- | ------------------------------------------------------- |
| **Generate from codebase** | Setup → Analyze → Classify → Prioritize → Generate      |
| **Update on changes**      | 3-level detection → Impact classify → Update affected   |
| **Organize**               | `test-cases/{module}/{TC-MODULE-NNN}.md`                |
| **Validate format**        | Check against `test-case-schema.yaml`                   |
| **Track coverage**         | Maintain `_traceability.yaml`                           |
| **Track dependencies**     | Maintain `_dependency-graph.yaml`, `_fingerprints.yaml` |

## Scripts Reference

This skill provides Python scripts for automation. All scripts require Python 3.8+ and PyYAML (installed via venv).

| Script                 | Purpose                                                                            | Usage                                                                                               |
| ---------------------- | ---------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------- |
| `generate_metadata.py` | Generate `_dependency-graph.yaml` and `_fingerprints.yaml` from source code        | `python scripts/generate_metadata.py --source-root src/ --test-cases-dir test-cases/`               |
| `detect_impact.py`     | Run 3-level impact detection to find affected test cases after code changes        | `python scripts/detect_impact.py --test-cases-dir test-cases/ --git-diff HEAD~1 --source-root src/` |
| `tc_utils.py`          | Shared utilities for YAML parsing, hashing, import resolution, function extraction | Imported by other scripts (not run directly)                                                        |
| `test_tc_scripts.py`   | Unit tests for all scripts to verify correct behavior                              | `python scripts/test_tc_scripts.py`                                                                 |

**All scripts run from the skill root directory.** Virtual environment setup is required (see Phase 1: SETUP).

## Core Workflow

```dot
digraph tc_workflow {
    rankdir=TB;
    setup [label="1. SETUP\nCheck Python, setup venv", shape=box, style=filled, fillcolor="#ffe6e6"];
    analyze [label="2. ANALYZE\nRead codebase structure", shape=box, style=filled, fillcolor="#e8f4fd"];
    classify [label="3. CLASSIFY\nIdentify E2E flows", shape=box, style=filled, fillcolor="#e8f4fd"];
    prioritize [label="4. PRIORITIZE\nRisk-based ordering", shape=box, style=filled, fillcolor="#e8f4fd"];
    generate [label="5. GENERATE\nWrite E2E test cases", shape=box, style=filled, fillcolor="#ccffcc"];
    review [label="6. REVIEW\nValidate & organize", shape=box, style=filled, fillcolor="#ccffcc"];
    metadata [label="7. GENERATE METADATA\nRun generate_metadata.py", shape=box, style=filled, fillcolor="#fff4cc"];
    maintain [label="8. MAINTAIN\nUpdate on changes", shape=box, style=filled, fillcolor="#ffffcc"];

    setup -> analyze -> classify -> prioritize -> generate -> review -> metadata;
    metadata -> maintain [label="ongoing"];
    maintain -> classify [label="code\nchanged"];
}
```

### Phase 1: SETUP — Environment Setup

**Goal:** Verify Python availability and setup virtual environment with required dependencies.

**CRITICAL:** This phase is MANDATORY. Do NOT proceed without completing it.

#### Step 1: Check Python Version

```bash
# Check if Python 3.8+ is available
python3 --version
# OR
python --version
```

**Required:** Python 3.8 or higher.

**If Python is NOT installed or version < 3.8:**

STOP immediately and alert user with installation instructions:

**macOS:**

```bash
brew install python3
# OR download from https://www.python.org/downloads/
```

**Linux (Ubuntu/Debian):**

```bash
sudo apt update
sudo apt install python3 python3-venv python3-pip
```

**Linux (Fedora/RHEL):**

```bash
sudo dnf install python3 python3-pip
```

**Windows:**

- Download installer from https://www.python.org/downloads/
- During installation, check "Add Python to PATH"
- Verify: `python --version` in Command Prompt

**DO NOT CONTINUE** without Python 3.8+.

#### Step 2: Setup Virtual Environment

**Unix (macOS/Linux):**

```bash
# Navigate to skill directory
cd /path/to/.claude/skills/test-case-from-codebase

# Run setup script
bash setup_env.sh
```

This script:

1. Checks for Python 3.8+
2. Creates `.venv/` directory in skill root
3. Installs PyYAML>=6.0 from `requirements.txt`

**Windows:**

```cmd
# Navigate to skill directory
cd C:\path\to\.claude\skills\test-case-from-codebase

# Create virtual environment
python -m venv .venv

# Activate virtual environment
.venv\Scripts\activate

# Install dependencies
pip install --upgrade pip
pip install -r requirements.txt
```

#### Step 3: Verify Environment

```bash
# Activate venv (if not already active)
source .venv/bin/activate  # Unix
# OR
.venv\Scripts\activate  # Windows

# Verify PyYAML is installed
python -c "import yaml; print(yaml.__version__)"

# Should output: 6.0 or higher
```

**Expected output:** `6.0` or higher.

If verification fails, re-run setup script or manually install: `pip install PyYAML>=6.0`

**Virtual environment location:** `{skill-root}/.venv/`

All Python scripts MUST run inside this virtual environment.

### Phase 2: ANALYZE — Read Codebase

**Goal:** Understand project structure, tech stack, and architecture with focus on user-facing flows.

1. **Identify project type and stack:**

   ```
   - Language(s) and framework(s)
   - Project structure (monorepo, microservices, monolith)
   - Entry points (UI pages, API routes, CLI commands)
   - Configuration files (package.json, requirements.txt, go.mod, etc.)
   ```

2. **Map user-facing architecture:**

   ```
   - UI layer → pages, screens, user interactions
   - API/Controller layer → endpoint handlers
   - Service/Business logic layer → workflows and state machines
   - Integration layer → external APIs, third-party services
   - Data layer → data models (for preconditions/postconditions)
   ```

3. **Identify user journeys:**
   ```
   - Authentication flows (signup, login, logout, password reset)
   - Core business workflows (checkout, order placement, data submission)
   - CRUD operations from user perspective (create account, edit profile)
   - Integration workflows (payment processing, email notifications)
   ```

### Phase 3: CLASSIFY — Identify E2E Testable Flows

**Focus:** User journeys and complete workflows, NOT individual functions or methods.

For each module/feature, identify E2E testable flows:

| Category               | What to Test (E2E Perspective)                      | Example                                               |
| ---------------------- | --------------------------------------------------- | ----------------------------------------------------- |
| **User Journeys**      | Complete end-to-end user tasks                      | "User completes checkout and receives confirmation"   |
| **Authentication**     | Login/logout/registration workflows                 | "User registers, verifies email, logs in"             |
| **Business Workflows** | Multi-step processes with state changes             | "Order: cart → checkout → payment → confirmation"     |
| **CRUD Flows**         | User-initiated create/read/update/delete operations | "User creates project, edits title, deletes it"       |
| **Integration Flows**  | Workflows involving external services               | "Payment processed via Stripe, user receives receipt" |
| **Error Scenarios**    | User-facing error handling and recovery             | "Payment fails, user retries with different card"     |
| **State Transitions**  | Status changes visible to users                     | "Order: pending → processing → shipped → delivered"   |

**E2E Test Case Characteristics:**

- Tests complete user flows from start to finish
- Spans multiple layers (UI → API → Service → Data)
- Validates user-visible outcomes, not internal state
- Includes realistic user data and scenarios
- Tests happy paths AND error recovery paths

**NOT E2E (skip these):**

- Individual function unit tests
- Internal API contract tests (unless user-facing)
- Database schema validations
- Internal helper function tests

### Phase 4: PRIORITIZE — Risk-Based Ordering

Assign priority based on **business impact** and **user visibility**:

| Priority          | Criteria                                     | Example                                      |
| ----------------- | -------------------------------------------- | -------------------------------------------- |
| **P0 (Critical)** | Core business flow, revenue impact, security | Checkout, payment processing, authentication |
| **P1 (High)**     | Major features, frequent user paths          | Search, registration, order management       |
| **P2 (Medium)**   | Supporting features, less common paths       | Profile settings, notifications, filters     |
| **P3 (Low)**      | Edge cases, cosmetic, rare scenarios         | Dark mode toggle, advanced settings          |

**Prioritize test case creation in P0 → P1 → P2 → P3 order.**

### Phase 5: GENERATE — Write E2E Test Cases

Use the AAA (Arrange-Act-Assert) pattern for ALL E2E test cases.

**AAA Pattern Structure:**

```markdown
## Arrange (Preconditions & Test Data)

[Set up initial state, create test data, configure environment]

## Act (Test Steps)

[Perform user actions in sequence]

## Assert (Expected Results)

[Verify outcomes and postconditions]
```

**CRITICAL RULES for writing E2E test cases:**

1. **One test case = one user journey.** Focus on complete workflows.
2. **Use AAA pattern.** Separate Arrange, Act, Assert sections clearly.
3. **Steps must be user actions.** Use imperative mood: "Navigate", "Click", "Enter", "Submit".
4. **Expected results must be user-visible.** "Confirmation page displays", "Email is received", "Order appears in history".
5. **Include realistic test data.** Exact inputs that a real user would provide.
6. **State preconditions explicitly.** What must exist before the test starts.
7. **State postconditions.** What state the system should be in after the test.

**E2E Test Case Template (AAA Pattern):**

See `test-case-template.md` in this directory for the full template.

**Minimal E2E structure:**

```markdown
---
id: TC-CHECKOUT-001
title: Complete checkout with credit card payment
suite: checkout
type: e2e
priority: P0
tags: [smoke, critical-path, happy-path]
preconditions:
  - User is logged in as "buyer@example.com"
  - Shopping cart contains 1 item (Product ID: PROD-123, Price: $50.00)
  - Test credit card is available (4242 4242 4242 4242)
source_files:
  - src/pages/Checkout.tsx
  - src/components/PaymentForm.tsx
  - src/services/paymentService.ts
source_functions:
  - file: src/services/paymentService.ts
    function: processPayment
    signature_hash: "a1b2c3d4"
postconditions:
  - Order is created with status "completed"
  - Inventory is decremented
  - Confirmation email is sent
---

## Description

Validates the complete checkout workflow from cart review through payment confirmation.
This is a P0 critical business path that ensures users can successfully purchase products.

## Arrange (Preconditions & Test Data)

**Initial State:**

- User account "buyer@example.com" exists and is authenticated
- Shopping cart contains:
  - Product: "Wireless Mouse"
  - ID: PROD-123
  - Quantity: 1
  - Price: $50.00

**Test Data:**

- Credit Card: 4242 4242 4242 4242 (test mode)
- Expiry: 12/28
- CVC: 123
- Billing Address: 123 Main St, San Francisco, CA 94105

## Act (Test Steps)

1. **Navigate** to `/checkout`
2. **Verify** cart summary displays:
   - Product: "Wireless Mouse"
   - Quantity: 1
   - Price: $50.00
   - Total: $50.00
3. **Enter** shipping address:
   - Name: "John Doe"
   - Address: "123 Main St"
   - City: "San Francisco"
   - State: "CA"
   - Zip: "94105"
4. **Click** "Continue to Payment"
5. **Enter** payment details:
   - Card Number: `4242 4242 4242 4242`
   - Expiry: `12/28`
   - CVC: `123`
6. **Click** "Place Order"
7. **Wait** for confirmation page to load

## Assert (Expected Results)

**Immediate Feedback:**

- [ ] Loading spinner displays during payment processing
- [ ] No error messages appear

**Confirmation Page:**

- [ ] Order confirmation page displays
- [ ] Order number is shown (format: ORD-XXXXXXXX)
- [ ] Order total matches cart total ($50.00)

**System State:**

- [ ] Order appears in user's order history
- [ ] Order status is "completed"
- [ ] Product inventory is decremented by 1
- [ ] Confirmation email is sent to buyer@example.com
- [ ] Payment is recorded in payment history

## Notes

This test validates the P0 critical path for revenue generation. Any failure in this flow
directly impacts business operations.
```

**Test Case ID Convention:**

```
TC-{MODULE}-{NUMBER}

MODULE = short uppercase identifier related to user flow (CHECKOUT, LOGIN, PROFILE, etc.)
NUMBER = 3-digit sequential (001, 002, 003)

Examples:
  TC-CHECKOUT-001  (checkout flow #1)
  TC-LOGIN-001     (login flow #1)
  TC-PROFILE-005   (profile management flow #5)
```

**Generating from source code:**

For each user flow, generate test cases covering:

```
HAPPY PATH:
- Normal user input → expected success outcome
- Complete workflow from start to finish

ERROR PATHS:
- Invalid input → user-visible error message
- Missing required fields → validation feedback
- Unauthorized access → redirect to login

EDGE CASES:
- Empty input, boundary values
- Network failures → retry mechanisms
- Session timeouts → re-authentication
- Concurrent operations (e.g., double-click submit)

RECOVERY PATHS:
- User can correct errors and retry
- Failed payments → user can try different card
- Validation errors → user can fix and resubmit
```

### Phase 6: REVIEW — Validate & Organize

**File organization:**

```
test-cases/
  checkout/
    TC-CHECKOUT-001-complete-checkout-credit-card.md
    TC-CHECKOUT-002-checkout-with-paypal.md
    TC-CHECKOUT-003-checkout-validation-errors.md
  authentication/
    TC-LOGIN-001-successful-login.md
    TC-LOGIN-002-invalid-credentials.md
    TC-LOGIN-003-password-reset-flow.md
  profile/
    TC-PROFILE-001-update-user-info.md
    TC-PROFILE-002-change-password.md
  _traceability.yaml
  _dependency-graph.yaml   # (generated in Phase 7)
  _fingerprints.yaml       # (generated in Phase 7)
  _coverage-summary.md
  _changelog.md            # maintenance audit trail
```

**Validation checklist per test case:**

- [ ] ID follows `TC-{MODULE}-{NNN}` format
- [ ] Title describes the user journey
- [ ] All required YAML fields present (id, title, suite, type, priority)
- [ ] AAA pattern is used (Arrange, Act, Assert sections)
- [ ] Steps are user actions (not function calls)
- [ ] Expected results are user-visible outcomes
- [ ] Preconditions are stated
- [ ] Postconditions are stated
- [ ] Source files are linked
- [ ] `source_functions` included with file/function mapping
- [ ] `dependencies` listed for transitive detection (if applicable)
- [ ] Priority is assigned (P0-P3)
- [ ] Tags are relevant
- [ ] Type is `e2e`

**Create traceability file:**

```yaml
# test-cases/_traceability.yaml
modules:
  checkout:
    source_files:
      - src/pages/Checkout.tsx
      - src/components/PaymentForm.tsx
      - src/services/paymentService.ts
    test_cases:
      - TC-CHECKOUT-001
      - TC-CHECKOUT-002
      - TC-CHECKOUT-003
    coverage_notes: "Refund flow not yet covered"

  authentication:
    source_files:
      - src/pages/Login.tsx
      - src/services/authService.ts
    test_cases:
      - TC-LOGIN-001
      - TC-LOGIN-002
      - TC-LOGIN-003
    coverage_notes: "MFA enrollment flow pending"
```

**Create coverage summary:**

```markdown
# test-cases/\_coverage-summary.md

# Test Coverage Summary

| Module    | P0    | P1    | P2    | P3    | Total  | Gaps           |
| --------- | ----- | ----- | ----- | ----- | ------ | -------------- |
| Checkout  | 2     | 3     | 2     | 1     | 8      | Refund flow    |
| Login     | 3     | 2     | 1     | 0     | 6      | MFA enrollment |
| Profile   | 1     | 2     | 3     | 2     | 8      | None           |
| **Total** | **6** | **7** | **6** | **3** | **22** |                |

Generated: 2026-02-07
Last updated: 2026-02-07
```

### Phase 7: GENERATE METADATA — Run generate_metadata.py

**Goal:** Create dependency graph and function fingerprints for Level 2/3 maintenance detection.

**IMPORTANT:** This phase is SEPARATE from Phase 6. Always run it AFTER test cases are generated and organized.

#### Step 1: Activate Virtual Environment

```bash
# Activate venv (if not already active)
source .venv/bin/activate  # Unix
# OR
.venv\Scripts\activate  # Windows
```

#### Step 2: Run Metadata Generation Script

```bash
# From skill root directory
python scripts/generate_metadata.py --source-root {SOURCE_ROOT} --test-cases-dir test-cases/

# Example
python scripts/generate_metadata.py --source-root src/ --test-cases-dir test-cases/
```

**Arguments:**

| Argument           | Required | Description                                            |
| ------------------ | -------- | ------------------------------------------------------ |
| `--source-root`    | Yes      | Root directory of source code (e.g., `src/`, `app/`)   |
| `--test-cases-dir` | Yes      | Directory containing test cases (e.g., `test-cases/`)  |
| `--languages`      | No       | Comma-separated: `ts`, `py`, `go`, `js` (default: all) |
| `--only`           | No       | `graph` or `fingerprints` — generate only one type     |

**This creates:**

- `test-cases/_dependency-graph.yaml` — import relationships for Level 2 transitive detection
- `test-cases/_fingerprints.yaml` — function signature + body hashes for Level 3 behavioral classification

**Both files are caches** — they can be regenerated anytime from source code.

**Why these files matter:**

- **Without `_dependency-graph.yaml`:** Maintenance degrades to Level 1 only (direct file matching), which misses transitive impacts
- **Without `_fingerprints.yaml`:** Level 3 defaults all impacts to MEDIUM, cannot distinguish behavioral changes from refactoring

**Example output:**

```yaml
# _dependency-graph.yaml
generated_at: "2026-02-07"
source_root: "src/"

files:
  src/pages/Checkout.tsx:
    imports:
      - src/components/PaymentForm.tsx
      - src/services/paymentService.ts
    imported_by:
      - src/app.tsx

  src/services/paymentService.ts:
    imports:
      - src/utils/api.ts
    imported_by:
      - src/pages/Checkout.tsx
```

```yaml
# _fingerprints.yaml
generated_at: "2026-02-07"

files:
  src/services/paymentService.ts:
    functions:
      processPayment:
        signature: "(data: PaymentInput) => Promise<PaymentResult>"
        signature_hash: "a1b2c3d4"
        body_hash: "9e8f7a6b5c4d3e2f"
        line_range: [15, 42]
```

#### Step 3: Verify Metadata Files

```bash
# Check files were created
ls -la test-cases/_dependency-graph.yaml
ls -la test-cases/_fingerprints.yaml

# Verify YAML is valid
python -c "import yaml; yaml.safe_load(open('test-cases/_dependency-graph.yaml'))"
python -c "import yaml; yaml.safe_load(open('test-cases/_fingerprints.yaml'))"
```

**Expected:** No errors, files exist and contain valid YAML.

### Phase 8: MAINTAIN — Update on Changes

See `maintenance-guide.md` in this directory for the full maintenance workflow.

**Multi-level impact detection** uses the metadata files from Phase 7:

```
Level 1 (Direct):     changed file → test cases with that file in source_files
Level 2 (Transitive): changed file → files that import it → test cases for those files
Level 3 (Behavioral): compare function signature + body hash → classify severity
```

**Quick maintenance flow:**

```bash
# 1. Activate venv
source .venv/bin/activate  # Unix

# 2. Detect changed files
git diff --name-only HEAD~1

# 3. Run multi-level detection script
python scripts/detect_impact.py --test-cases-dir test-cases/ --git-diff HEAD~1 --source-root src/ --output impact-report.yaml

# 4. Read impact-report.yaml
# 5. Update test cases ordered by impact (HIGH → MEDIUM → LOW)
# 6. Create new test cases for new features (include source_functions)
# 7. Archive obsolete test cases
# 8. Regenerate metadata
python scripts/generate_metadata.py --source-root src/ --test-cases-dir test-cases/
# 9. Append to changelog
```

**After every maintenance pass, append to `test-cases/_changelog.md`:**

```markdown
## [{date}] - {context}

### Detection Summary

- Method: 3-level detection (direct + transitive + behavioral)
- Changed files: {N}
- Impacted test cases: {N} ({N} HIGH, {N} MEDIUM, {N} LOW)

### Updated

- TC-XXX-NNN: {what changed} (vX.X → vX.X) [impact level]

### Created

- TC-XXX-NNN: {new flow description}

### Archived

- TC-XXX-NNN: {reason}

### Skipped (No Behavioral Change)

- TC-XXX-NNN: {reason} [LOW]
```

**Chunked processing** for large change sets (15+ files): group by module and process sequentially. For 50+ files, dispatch parallel agents per module (use your platform's parallel execution capability). See `maintenance-guide.md` for details.

**Scripts used in maintenance:**

- `detect_impact.py` — Run 3-level detection, output impacted test cases with severity
- `generate_metadata.py` — Regenerate fingerprints and dependency graph after updates
- `tc_utils.py` — Shared utilities (imported by other scripts)

## Test Case Format

Each test case is a **Markdown file with YAML frontmatter** using the **AAA (Arrange-Act-Assert) pattern**.

This format is:

- Readable by all AI agents (Claude, Codex, Gemini, Copilot)
- Renderable on GitHub/GitLab/Bitbucket
- Version-control friendly (clean git diffs)
- Parseable programmatically via YAML frontmatter parsers

**E2E Test Case Structure (AAA Pattern):**

```markdown
---
id: TC-MODULE-NNN
title: "{User journey description}"
suite: "{module}"
type: e2e
priority: P0|P1|P2|P3
tags: [smoke, regression, happy-path]
preconditions:
  - "{Precondition 1}"
  - "{Precondition 2}"
source_files:
  - "{file}"
source_functions:
  - file: "{file}"
    function: "{function_name}"
    signature_hash: "{hash}"
postconditions:
  - "{Expected state after test}"
---

## Description

{Brief explanation of what this test validates and why it matters from user perspective}

## Arrange (Preconditions & Test Data)

**Initial State:**

- {State requirement 1}
- {State requirement 2}

**Test Data:**

- {Data item 1}
- {Data item 2}

## Act (Test Steps)

1. **{Action verb}** {user action with specific data}
2. **{Action verb}** {next user action}
3. **{Verify}** {intermediate check}
4. **{Action verb}** {final user action}

## Assert (Expected Results)

**Immediate Feedback:**

- [ ] {User-visible outcome 1}
- [ ] {User-visible outcome 2}

**Final State:**

- [ ] {System state verification 1}
- [ ] {System state verification 2}

## Notes

{Any additional context, known issues, or dependencies}
```

See `test-case-template.md` for the full template with all fields.
See `test-case-schema.yaml` for validation schema.

## Traceability & Metadata Files

### `_traceability.yaml` — Source ↔ Test Case mapping

```yaml
# _traceability.yaml
modules:
  checkout:
    source_files:
      - src/pages/Checkout.tsx
      - src/components/PaymentForm.tsx
      - src/services/paymentService.ts
    test_cases:
      - TC-CHECKOUT-001
      - TC-CHECKOUT-002
    coverage_notes: "Refund flow not yet covered"
```

### `_dependency-graph.yaml` — Import relationships (for Level 2 detection)

Maps which files import which other files. Used by the maintenance workflow to detect transitive impacts (e.g., if `api.ts` changes, test cases for `paymentService.ts` which imports it are also flagged).

Generated by `scripts/generate_metadata.py` in Phase 7.

### `_fingerprints.yaml` — Function hashes (for Level 3 detection)

Stores function signature hashes and body hashes for each source file referenced by test cases. Used to classify changes as behavioral (HIGH/MEDIUM) vs. cosmetic (LOW/NONE).

Generated by `scripts/generate_metadata.py` in Phase 7.

**Both metadata files are caches** — they can be regenerated entirely from source code at any time.

## Multi-Agent Compatibility

This skill produces **Markdown + YAML frontmatter** output — the most universally readable format across all AI coding agents. Any agent that can read files can use these test cases.

**Design principles for cross-agent compatibility:**

- All instructions use imperative, step-by-step language (no platform-specific invocations)
- Output format is plain Markdown files with YAML frontmatter — renderable on GitHub/GitLab/Bitbucket
- Python scripts use standard CLI arguments — any agent that can run shell commands can use them
- No proprietary APIs or platform-specific dependencies

**Platform-specific integration notes:**

| Platform                                 | Integration                                                                                                       |
| ---------------------------------------- | ----------------------------------------------------------------------------------------------------------------- |
| **Claude Code**                          | Load this skill file, then follow the 8-phase workflow. Claude reads/writes test case files directly.             |
| **OpenAI Codex / ChatGPT**               | Include SKILL.md content in system prompt or as a reference file. Codex reads Markdown natively.                  |
| **Google Gemini**                        | Provide SKILL.md as context. Gemini parses Markdown + YAML frontmatter without issues.                            |
| **GitHub Copilot**                       | Place test case files in workspace. Copilot can read them and generate matching executable tests.                 |
| **Cursor / Windsurf / Other IDE Agents** | Add this skill directory to project context. Follow the 8-phase workflow as documented.                           |
| **Any LLM Agent**                        | Provide SKILL.md as instructions. The agent reads source code → follows workflow → outputs `.md` test case files. |

**Prompt template for any agent:**

```
You are a QA engineer. Follow the instructions in SKILL.md to generate E2E test cases.

1. Read the codebase in {SOURCE_ROOT}
2. Follow the 8-phase workflow: SETUP → ANALYZE → CLASSIFY → PRIORITIZE → GENERATE → REVIEW → GENERATE METADATA → MAINTAIN
3. Output test cases as Markdown files with YAML frontmatter in test-cases/ directory
4. Use the AAA pattern (Arrange-Act-Assert) for every test case
5. Run Python scripts for metadata generation and impact detection
```

**Prompt template for converting test cases to executable tests:**

```
Read the test cases in test-cases/ directory.
Each .md file contains an E2E test case with YAML frontmatter (id, title, suite, type, priority).
The test case body uses the AAA pattern (Arrange-Act-Assert).
Generate executable test code that implements each test case.
Follow the steps exactly as documented.
Use the project's existing test framework.
```

## Coverage Summary Template

After generating test cases, create a `_coverage-summary.md`:

```markdown
# Test Coverage Summary

| Module    | P0    | P1    | P2    | P3    | Total  | Gaps           |
| --------- | ----- | ----- | ----- | ----- | ------ | -------------- |
| Checkout  | 2     | 3     | 2     | 1     | 8      | Refund flow    |
| Login     | 3     | 2     | 1     | 0     | 6      | MFA enrollment |
| Profile   | 1     | 2     | 3     | 2     | 8      | None           |
| **Total** | **6** | **7** | **6** | **3** | **22** |                |

Generated: 2026-02-07
Last updated: 2026-02-07
```

## Common Mistakes

| Mistake                              | Fix                                               |
| ------------------------------------ | ------------------------------------------------- |
| Testing functions instead of flows   | Focus on complete user journeys                   |
| Missing AAA structure                | Always separate Arrange, Act, Assert              |
| Steps say "it should work"           | Write specific user actions and outcomes          |
| Combining multiple flows in one test | Split into separate test cases                    |
| Missing preconditions                | State every assumption explicitly                 |
| No realistic test data               | Include exact input values a user would provide   |
| Testing implementation not behavior  | Focus on WHAT users see, not HOW code works       |
| Skipping error recovery paths        | Always cover error scenarios and user recovery    |
| No traceability                      | Link every test case to source files              |
| Stale test cases                     | Run maintenance workflow on code changes          |
| Not using scripts                    | Use `generate_metadata.py` and `detect_impact.py` |

## Red Flags — STOP and Fix

- Test case tests a single function (not E2E)
- Test case has no AAA structure
- Test case has no user-visible expected results
- Steps are vague ("test the feature")
- No source files linked
- Priority not assigned
- Test case tests internal implementation details
- Duplicate test cases covering same user journey
- Test data references "use any value"
- Type is not `e2e`
- Python environment not setup (scripts will fail)
