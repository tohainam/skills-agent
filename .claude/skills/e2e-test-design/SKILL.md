---
name: e2e-test-design
description: "Use after completing a feature, fixing a bug, or merging a PR to generate or update E2E test case documentation. Use when codebase has no structured test specifications, test cases are stale after code changes, or need git-based impact analysis on existing test cases. Use when asked to create QA test plans, build test suites, analyze testable behaviors, or establish requirements-to-test traceability. Use when Confluence wiki specs need to be converted into structured test cases."
---

# E2E Test Case Writing

## Overview

Generate structured E2E test case documentation from **source code**, **Confluence wiki specs**, or **both combined**. Maintain them when code or wiki specs change.

**Core principle:** Test cases document WHAT the system should do from an end-user perspective, not HOW it's implemented. Every test case must be traceable to source code and verifiable by both humans and AI agents.

**This skill generates test case DOCUMENTATION (specifications), not executable test code.**

**Focus:** End-to-End (E2E) test cases that validate complete user journeys and workflows using the Arrange-Act-Assert (AAA) pattern.

## When to Use

**Use for:**

- New project needs E2E test case documentation
- Existing codebase has no structured test cases for user workflows
- Confluence wiki specs describe features that need test cases
- Code changed and test cases need updating
- Wiki spec changed and linked test cases need review
- QA team needs detailed manual test specifications for user journeys
- Need traceability between requirements and test coverage
- Onboarding — new team members need to understand user flows and system behavior

**Don't use for:**

- Writing executable Playwright automation tests (use `e2e-test-automation` skill instead)
- Writing executable unit/integration tests (use test-driven development approach)
- One-off bug verification (use systematic debugging approach)
- Performance benchmarking
- Low-level API or unit test documentation (this skill focuses on E2E user flows)

## Input Modes

| Mode | Input Sources | When to Use |
|------|--------------|-------------|
| **Codebase only** | Source code analysis | Standard development workflow |
| **Wiki only** | Confluence wiki specs | Spec-first teams, no codebase access |
| **Combined** | Source code + Confluence wiki specs | Full traceability from spec to code to test |

## Integration with e2e-test-automation Skill

These two skills form a complete QA pipeline:

```
e2e-test-design                        e2e-test-automation
───────────────                        ───────────────────
Source code / Wiki specs               Test case .md files
        ↓                                       ↓
  Analyze & classify                     Detect & filter
        ↓                                       ↓
  Generate .md test cases ──────────→    Generate .spec.ts tests
        ↓                                       ↓
  Maintain on code/wiki changes ───→     Maintain on .md changes
```

**Shared artifacts:**

| Artifact | Owner | Consumer |
|---|---|---|
| `test-cases/*.md` | e2e-test-design | e2e-test-automation (reads) |
| `automation_status` field | Both (e2e-test-automation updates it) | Both |
| `automation_test_file` field | e2e-test-automation (adds it) | e2e-test-design (reads) |
| `impact-report.yaml` | e2e-test-design (generates) | e2e-test-automation (reads for targeted maintenance) |

**After generating test cases**, use `e2e-test-automation` to convert them into executable Playwright tests. Set `automation_status: to_be_automated` on test cases that are ready for automation.

## Skill Root Directory

This skill's files (SKILL.md, scripts/, templates/) live in a **skill root directory** (`{SKILL_ROOT}`). The location depends on your platform:

| Platform | Typical Location |
|---|---|
| **Claude Code** | `{PROJECT_ROOT}/.claude/skills/e2e-test-design/` |
| **Cursor / Windsurf** | `{PROJECT_ROOT}/.cursor/skills/e2e-test-design/` or project root |
| **Codex / Gemini / Other** | Any directory — provide SKILL.md as context to the agent |

Throughout this document, `{SKILL_ROOT}` refers to whichever directory contains this SKILL.md file.

## Output Directory

**CRITICAL:** Test cases are ALWAYS created at the **project root**, NOT inside the skill directory.

```
{PROJECT_ROOT}/test-cases/          ← All test case files go here
{SKILL_ROOT}/...                    ← Skill code lives here (DO NOT put test cases here)
```

All script commands MUST use the absolute path to the project root's `test-cases/` directory:
- `--test-cases-dir {PROJECT_ROOT}/test-cases/`
- `--output-dir {PROJECT_ROOT}/test-cases/`

Where `{PROJECT_ROOT}` is the root of the user's project (the primary working directory).

## Quick Reference

| Action                     | Command/Approach                                        |
| -------------------------- | ------------------------------------------------------- |
| **Generate from codebase** | Setup → Analyze → Classify → Prioritize → Generate      |
| **Update on changes**      | 3-level detection → Impact classify → Update affected   |
| **Organize**               | `{PROJECT_ROOT}/test-cases/{module}/{TC-MODULE-NNN}.md` |
| **Validate format**        | Check against `test-case-schema.yaml`                   |
| **Track coverage**         | Maintain `_traceability.yaml`                           |
| **Track dependencies**     | Maintain `_dependency-graph.yaml`, `_fingerprints.yaml` |

## Scripts Reference

This skill provides Python scripts for automation. All scripts require Python 3.8+ and dependencies from `requirements.txt` (installed via venv).

| Script                 | Purpose                                                                            | Usage                                                                                               |
| ---------------------- | ---------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------- |
| `generate_metadata.py` | Generate `_dependency-graph.yaml` and `_fingerprints.yaml` from source code        | `python scripts/generate_metadata.py --source-root {PROJECT_ROOT}/src/ --test-cases-dir {PROJECT_ROOT}/test-cases/`               |
| `detect_impact.py`     | Run 3-level impact detection for code + wiki changes                               | `python scripts/detect_impact.py --test-cases-dir {PROJECT_ROOT}/test-cases/ --git-diff HEAD~1 --source-root {PROJECT_ROOT}/src/` |
| `wiki_fetcher.py`      | Fetch Confluence wiki pages, download images, cache locally                        | `python scripts/wiki_fetcher.py --base-url URL --page-ids 12345 --auth-email E --auth-token T --output-dir {PROJECT_ROOT}/test-cases/`      |
| `wiki_diff.py`         | Compare cached wiki vs current, detect impacted test cases                         | `python scripts/wiki_diff.py --base-url URL --page-ids 12345 --auth-email E --auth-token T --test-cases-dir {PROJECT_ROOT}/test-cases/`         |
| `ocr_images.py`        | Run EasyOCR on wiki screenshot images, save text as `.txt` sidecar files           | `python scripts/ocr_images.py --assets-dir {PROJECT_ROOT}/test-cases/_assets/`                      |
| `tc_utils.py`          | Shared utilities for YAML parsing, hashing, import resolution, function extraction | Imported by other scripts (not run directly)                                                        |
| `test_tc_scripts.py`   | Unit tests for all scripts to verify correct behavior                              | `python scripts/test_tc_scripts.py`                                                                 |

**All scripts run from the skill root directory.** Virtual environment setup is required (see Phase 1: SETUP).

## Core Workflow

```dot
digraph tc_workflow {
    rankdir=TB;
    configure [label="0. CONFIGURE SOURCES\nChoose input mode", shape=box, style=filled, fillcolor="#f0e6ff"];
    setup [label="1. SETUP\nCheck Python, setup venv", shape=box, style=filled, fillcolor="#ffe6e6"];
    analyze [label="2. ANALYZE\nRead codebase + wiki", shape=box, style=filled, fillcolor="#e8f4fd"];
    fetch_wiki [label="2.5. FETCH WIKI\nDownload pages & images", shape=box, style=filled, fillcolor="#e6f0ff"];
    ask_ocr [label="2.5b. ASK OCR\nMUST ask user about OCR", shape=diamond, style=filled, fillcolor="#ffcccc"];
    classify [label="3. CLASSIFY\nIdentify E2E flows", shape=box, style=filled, fillcolor="#e8f4fd"];
    prioritize [label="4. PRIORITIZE\nRisk-based ordering", shape=box, style=filled, fillcolor="#e8f4fd"];
    generate [label="5. GENERATE\nWrite E2E test cases", shape=box, style=filled, fillcolor="#ccffcc"];
    review [label="6. REVIEW\nValidate & organize", shape=box, style=filled, fillcolor="#ccffcc"];
    metadata [label="7. GENERATE METADATA\nRun generate_metadata.py", shape=box, style=filled, fillcolor="#fff4cc"];
    maintain [label="8. MAINTAIN\nUpdate on code/wiki changes", shape=box, style=filled, fillcolor="#ffffcc"];

    configure -> setup -> analyze;
    analyze -> fetch_wiki [label="if wiki\nmode"];
    analyze -> classify [label="if codebase\nonly"];
    fetch_wiki -> ask_ocr;
    ask_ocr -> classify;
    classify -> prioritize -> generate -> review -> metadata;
    metadata -> maintain [label="ongoing"];
    maintain -> classify [label="code/wiki\nchanged"];
}
```

### Phase 0: CONFIGURE SOURCES — Choose Input Mode

**Goal:** Determine which input sources to use for test case generation.

Ask or determine: **Where do the feature specifications come from?**

| Mode | Sources | Config |
|------|---------|--------|
| **Codebase only** | Source code files | Proceed to Phase 1, skip Phase 2.5 |
| **Wiki only** | Confluence pages | Need: base URL, page IDs, auth credentials. Skip codebase analysis in Phase 2 |
| **Combined** | Source code + Confluence | Both codebase and wiki credentials needed |

**For wiki modes, you need:**
- Confluence base URL (e.g., `https://company.atlassian.net`)
- Page IDs of specification pages
- Authentication (one of):
  - **Cloud:** Auth email + API token (Atlassian API token, NOT password)
  - **Data Center / Server:** Personal Access Token (PAT)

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
cd {SKILL_ROOT}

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
cd {SKILL_ROOT}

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

### Phase 2.5: FETCH WIKI CONTENT — Download & Cache Wiki Specs

**Goal:** Fetch Confluence wiki pages, download images, and cache locally for analysis.

**Skip this phase** if input mode is "Codebase only".

```bash
# Activate venv
source .venv/bin/activate

# Fetch wiki pages and download images
# IMPORTANT: --output-dir MUST point to {PROJECT_ROOT}/test-cases/

# Cloud (email + API token):
python scripts/wiki_fetcher.py \
  --base-url https://domain.atlassian.net \
  --page-ids 12345 67890 \
  --auth-email user@domain.com \
  --auth-token API_TOKEN \
  --output-dir {PROJECT_ROOT}/test-cases/

# Data Center / Server (Personal Access Token):
python scripts/wiki_fetcher.py \
  --base-url https://confluence.company.com \
  --page-ids 12345 67890 \
  --auth-pat YOUR_PERSONAL_ACCESS_TOKEN \
  --output-dir {PROJECT_ROOT}/test-cases/
```

**This creates (all under `{PROJECT_ROOT}/test-cases/`):**

- `{PROJECT_ROOT}/test-cases/_wiki-cache/{page-id}/v{N}.html` — raw storage format (XHTML)
- `{PROJECT_ROOT}/test-cases/_wiki-cache/{page-id}/v{N}.md` — converted Markdown for readability
- `{PROJECT_ROOT}/test-cases/_wiki-cache/{page-id}/meta.yaml` — version tracking
- `{PROJECT_ROOT}/test-cases/_assets/{page-id}/` — downloaded images
- `{PROJECT_ROOT}/test-cases/_wiki-sources.yaml` — page tracking index

**After fetching:** Read the cached Markdown files to understand the wiki spec content. Use this alongside codebase analysis in Phase 2 to build a complete picture of the feature.

#### MANDATORY GATE: Ask User About OCR Wiki Images

**BLOCKING REQUIREMENT — THIS IS A HARD STOP.**

After wiki images are downloaded, you MUST ask the user and wait for their answer before doing anything else. This is a gate — Phase 3 and all subsequent phases are BLOCKED until the user responds.

**Step 1: Output this question to the user (and NOTHING else):**

> **{N} wiki images have been downloaded. Would you like to run OCR to extract text from screenshots?**
>
> OCR reads UI labels, button text, and field values from screenshots. (First run downloads ~500MB for EasyOCR + language models)
>
> - **Yes** — Run EasyOCR (languages: en + project-specific). Results saved as `.txt` sidecar files.
> - **No** — Skip OCR, continue generating test cases from existing spec text. OCR can be run later (Phase 5.6).

**Step 2: STOP. Do NOT output anything else in the same response.**

Your response must END immediately after the question above. Do not add any analysis, classification, test case drafts, or "while waiting" work. The next action you take must be based on the user's answer.

**FORBIDDEN — do NOT do any of these:**
- ❌ Adding work after the question ("While waiting, I'll start Phase 3...")
- ❌ Classifying test flows in the same response as the question
- ❌ Reading more files or screenshots after asking
- ❌ Starting to write test cases before the user responds

**After user responds YES:**

1. Ensure OCR dependencies are installed:
   ```bash
   source .venv/bin/activate
   pip install -r requirements.txt  # includes easyocr, Pillow
   ```

2. Run OCR on downloaded images:
   ```bash
   # Default languages: en (add project-specific languages as needed)
   python scripts/ocr_images.py --assets-dir {PROJECT_ROOT}/test-cases/_assets/

   # For a specific page only
   python scripts/ocr_images.py --assets-dir {PROJECT_ROOT}/test-cases/_assets/ --page-id 12345

   # Custom languages (e.g., Vietnamese + Japanese + English)
   python scripts/ocr_images.py --assets-dir {PROJECT_ROOT}/test-cases/_assets/ --languages vi ja en ko
   ```

   **Language compatibility note:** EasyOCR requires Japanese (ja), Korean (ko), Chinese (ch_sim/ch_tra)
   to run in separate readers with only English. The script handles this automatically — when you pass
   `--languages vi ja en`, it creates 2 passes: `[vi, en]` and `[ja, en]`, then picks the highest-confidence
   result per image (using EasyOCR's per-region confidence scores). This correctly handles CJK languages
   where correct text is shorter than garbled Latin transliterations but has higher confidence.

   **Common language codes:** `en` (English), `vi` (Vietnamese), `ja` (Japanese), `ko` (Korean),
   `zh` (Chinese Simplified), `fr` (French), `de` (German), `es` (Spanish), `th` (Thai).

3. OCR results are saved as `.txt` sidecar files (e.g., `att123.png` → `att123.png.txt`).
   TestCase Hub automatically picks these up and shows expandable OCR text under each thumbnail.

**After user responds NO:** Skip OCR and continue to Phase 3. OCR can always be run later as a standalone step (see Phase 5.6).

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
automation_status: to_be_automated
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

**For wiki-sourced test cases**, also include in frontmatter:

```yaml
wiki_sources:
  - page_id: "12345"
    title: "Feature Spec Page Title"
    space_key: "PROJ"
    version: 15
    url: "https://domain.atlassian.net/wiki/spaces/PROJ/pages/12345"
    sections: ["Requirements", "User Flow"]
wiki_images:
  - path: "_assets/12345/workflow-diagram.png"
    original_url: "https://domain.atlassian.net/wiki/download/..."
    description: "Workflow diagram showing the 3-step process"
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

**Generating from source code — Test Scenario Matrix:**

For each user flow, generate test cases across ALL applicable categories. Set the `test_type` field in frontmatter to categorize each test case.

| Category | `test_type` | What to Test | Min per Flow | Example |
|---|---|---|---|---|
| **Happy Path** | `happy_path` | Normal input, expected success, complete workflow | 1-2 TCs | User logs in with valid credentials → dashboard |
| **Negative / Error Path** | `negative` | Invalid input, unauthorized access, missing data | 2-3 TCs | Login with SQL injection `' OR 1=1 --` in email field → error message, no auth bypass |
| **Boundary Values** | `boundary` | Min/max input length, empty input, exact limits | 2-3 TCs | Form field with exactly max-length characters (e.g., 255 chars) → accepted; 256 chars → rejected |
| **Edge Cases** | `edge_case` | Concurrent ops, timeouts, unusual but valid input | 1-2 TCs | Unicode emoji in username field → handled correctly |
| **Security** | `security` | XSS, injection, auth bypass, CSRF, privilege escalation | 1-2 TCs | Access admin endpoint `/admin/users` without authentication → 401/403 redirect |
| **State Transitions** | `state_transition` | Invalid state changes, out-of-order actions | 1-2 TCs | Try to checkout with empty cart → error; try to pay before selecting shipping → blocked |
| **Recovery** | `recovery` | Error correction, retry after failure, session restore | 1-2 TCs | Payment fails → user retries with different card → success |
| **Destructive** | `destructive` | Double-submit, back-button after submit, tab close during process | 1-2 TCs | Double-click "Place Order" rapidly → only 1 order created, no duplicate charge |
| **Accessibility** | `accessibility` | Keyboard-only navigation, screen reader, focus management | 1 TC (P2) | Complete checkout using only keyboard (Tab, Enter, Space) → all steps accessible |

**Coverage Rule:** Each P0/P1 user flow MUST have at least:
- 1 happy path test case
- 1 negative test case
- 1 boundary test case
- 1 security test case (for auth/payment/data entry flows)

**Concrete examples per category:**

```
HAPPY PATH (test_type: happy_path):
- Normal user input → expected success outcome
- Complete workflow from start to finish

NEGATIVE / ERROR PATH (test_type: negative):
- Invalid input → user-visible error message (e.g., email without @)
- Missing required fields → validation feedback
- Unauthorized access → redirect to login
- SQL injection payload in input fields → safely rejected
- XSS payload `<script>alert(1)</script>` in text fields → escaped/rejected

BOUNDARY VALUES (test_type: boundary):
- Empty input → appropriate error message
- Single character input → accepted or rejected per spec
- Exactly max-length input (e.g., 255 chars) → accepted
- Max-length + 1 input → rejected with clear message
- Zero quantity in cart → handled gracefully
- Maximum quantity (e.g., 9999) → accepted or capped

EDGE CASES (test_type: edge_case):
- Unicode/emoji in input fields → handled correctly
- Very long single word (no spaces, 1000+ chars) → handled
- Network timeout during form submission → appropriate error
- Session timeout mid-workflow → re-authentication prompt
- Browser back button during multi-step process → state preserved

SECURITY (test_type: security):
- Access protected endpoint without authentication → 401/redirect
- Access another user's data with modified URL/ID → 403
- CSRF token missing or invalid → request rejected
- API rate limiting → 429 after threshold
- File upload with executable extension → rejected

STATE TRANSITIONS (test_type: state_transition):
- Submit form when already submitted → prevented
- Navigate to step 3 without completing step 1 → redirected
- Cancel mid-process → state cleaned up properly
- Order status: try to ship already-delivered order → blocked

RECOVERY (test_type: recovery):
- User corrects validation errors and resubmits → success
- Failed payment → user tries different card → success
- Network error → user retries → previous input preserved
- Session restored after browser crash → state recovered

DESTRUCTIVE (test_type: destructive):
- Double-click submit button rapidly → single action only
- Browser back after successful payment → no re-charge
- Close tab during file upload → no corrupted data
- Refresh page during checkout → cart preserved
- Multiple tabs: complete action in tab A, try same in tab B → handled

ACCESSIBILITY (test_type: accessibility):
- Complete flow using keyboard only (Tab, Enter, Space)
- Screen reader announces form errors and success states
- Focus moves logically through form fields
- Color is not the only indicator of state (errors, success)
```

**Coverage Adequacy Checklist:**

Before completing Phase 5, validate:
- [ ] Every P0 flow has >= 3 test types (happy + negative + boundary at minimum)
- [ ] Every P1 flow has >= 2 test types (happy + negative at minimum)
- [ ] Security test cases exist for all auth/payment/data entry flows
- [ ] At least 1 destructive test per P0 flow
- [ ] Total negative:happy ratio is at least 1:1 (equal or more negative than happy path TCs)
- [ ] `test_type` field is set in every test case's frontmatter

### Phase 5.5: LINK WIKI IMAGES — Map Screenshots to Test Cases

**Goal:** Link downloaded wiki images (screenshots, diagrams) to the test cases that reference the corresponding wiki sections.

**Skip this phase** if input mode is "Codebase only" or wiki pages have no images.

#### Why This Matters

Wiki spec pages often contain annotated screenshots showing exact UI state for each feature section. Linking these images to test cases provides:
- Visual reference for QA testers executing the test
- Baseline screenshots for visual regression testing
- Traceability from spec visual → test case → actual behavior

#### Step 1: Build Section-to-Image Mapping

Parse the cached wiki HTML to map each section heading to its main screenshot (the first `<ac:image>` element under each heading, before the specification table).

```bash
# Activate venv
source .venv/bin/activate

# Use Python to parse HTML and map sections to downloaded images
python3 -c "
from bs4 import BeautifulSoup
import requests, base64

# 1. Get attachment ID→filename mapping from API
# 2. Parse HTML to find first image per section heading
# 3. Map: section → downloaded filename (att{ID}.ext)
"
```

The mapping identifies which downloaded image file (`_assets/{page-id}/{filename}`) corresponds to which wiki section (e.g., "1.2 Create New Campaign" → `att426066.png`).

#### Step 2: Add `wiki_images` to Test Case Frontmatter

For each test case, identify which wiki section(s) it covers, then add the corresponding images to the `wiki_images` field in YAML frontmatter:

```yaml
wiki_images:
  - path: "_assets/{page-id}/{filename}"
    description: "Screenshot: {section name} - {brief description of what it shows}"
```

**Mapping rules:**
- Each test case's `wiki_sources[].sections` field tells you which wiki sections it covers
- Map those sections to their main screenshot using the section-to-image mapping
- Include ALL relevant screenshots (main page view + detail views)
- A test case may reference images from multiple sections

**Example:**

```yaml
# TC-CAMP-001 covers section "1.2 Create New Campaign"
wiki_images:
  - path: "_assets/360682/att426066.png"
    description: "Screenshot: Create new campaign popup with input fields"
```

#### Step 3: Include Spec Element Screenshots (Optional)

For detailed test cases, you can also link individual UI element screenshots from the "Specification" sub-sections. These appear after the main screenshot and correspond to specific fields/buttons in the spec table.

```yaml
wiki_images:
  - path: "_assets/360682/att426066.png"
    description: "Screenshot: Full create campaign popup"
  - path: "_assets/360682/att426084.png"
    description: "Screenshot: Campaign Name field (textbox, required)"
  - path: "_assets/360682/att426090.png"
    description: "Screenshot: Start Date date picker"
```

**Only include element-level screenshots when they add value** (e.g., complex UI components, unusual interactions). Don't include every single field screenshot.

### Phase 5.6: OCR WIKI IMAGES — Extract Text from Screenshots (Standalone)

**Use this phase** if OCR was skipped during Phase 2.5, or to re-run OCR with different settings (e.g., additional languages, force refresh).

**Prerequisites:** Virtual environment set up (Phase 1), wiki images fetched (Phase 2.5).

**ASK the user before running** if this phase was not already offered in Phase 2.5. Output the question and STOP — do not proceed until the user responds.

```bash
# Activate venv
source .venv/bin/activate  # Unix/macOS
# .venv\Scripts\activate   # Windows

# Install OCR dependencies (first time only)
pip install -r requirements.txt

# Run OCR (specify languages relevant to your project)
python scripts/ocr_images.py --assets-dir {PROJECT_ROOT}/test-cases/_assets/ --languages en
```

**`ocr_images.py` arguments:**

| Argument       | Required | Description                                               |
| -------------- | -------- | --------------------------------------------------------- |
| `--assets-dir` | Yes      | Path to `_assets/` directory containing downloaded images |
| `--page-id`    | No       | Only process images for a specific wiki page ID           |
| `--languages`  | No       | OCR languages, space-separated (default: `en`). Add project-specific languages as needed (e.g., `vi ja en`). Incompatible languages auto-split into multi-pass. |
| `--force`      | No       | Re-run OCR even if `.txt` file already exists             |
| `--gpu`        | No       | Use GPU acceleration if available                         |

**Output:** For each image `att123.png`, creates `att123.png.txt` in the same directory.

**Cross-platform notes:**
- **macOS:** SSL certificates are auto-fixed at runtime via `certifi`. Setup script also patches certificates.
- **Windows:** Use `.venv\Scripts\activate` instead of `source .venv/bin/activate`.
- **Linux:** Works out of the box. GPU acceleration requires CUDA.

**First run note:** EasyOCR downloads language models (~100MB per language group). All dependencies stay in the skill's `.venv/` — no global installation.

**TestCase Hub integration:** The server automatically reads `.txt` sidecar files and injects `ocr_text` into wiki_images data. The UI shows an expandable "OCR" button under each thumbnail.

### Phase 6: REVIEW — Validate & Organize

**File organization (all under `{PROJECT_ROOT}/test-cases/`):**

```
{PROJECT_ROOT}/
  test-cases/                    ← All test case files here (at project root!)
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
    _dependency-graph.yaml       # (generated in Phase 7)
    _fingerprints.yaml           # (generated in Phase 7)
    _coverage-summary.md
    _changelog.md                # maintenance audit trail
  {SKILL_ROOT}/
    e2e-test-design/             ← Skill code only (NOT test case output)
```

**Validation checklist per test case:**

- [ ] ID follows `TC-{MODULE}-{NNN}` format
- [ ] Title describes the user journey
- [ ] All required YAML fields present (id, title, suite, priority)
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
- [ ] `automation_status` set (`manual` or `to_be_automated`) — ask user which TCs are ready for automation
- [ ] `wiki_images` linked for wiki-sourced test cases (Phase 5.5)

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
# IMPORTANT: --test-cases-dir MUST point to {PROJECT_ROOT}/test-cases/
python scripts/generate_metadata.py --source-root {PROJECT_ROOT}/src/ --test-cases-dir {PROJECT_ROOT}/test-cases/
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
# Check files were created (use absolute path to project root)
ls -la {PROJECT_ROOT}/test-cases/_dependency-graph.yaml
ls -la {PROJECT_ROOT}/test-cases/_fingerprints.yaml

# Verify YAML is valid
python -c "import yaml; yaml.safe_load(open('{PROJECT_ROOT}/test-cases/_dependency-graph.yaml'))"
python -c "import yaml; yaml.safe_load(open('{PROJECT_ROOT}/test-cases/_fingerprints.yaml'))"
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

**Quick maintenance flow (code changes):**

```bash
# 1. Activate venv
source .venv/bin/activate  # Unix

# 2. Detect changed files
git diff --name-only HEAD~1

# 3. Run multi-level detection script (use {PROJECT_ROOT} paths)
python scripts/detect_impact.py --test-cases-dir {PROJECT_ROOT}/test-cases/ --git-diff HEAD~1 --source-root {PROJECT_ROOT}/src/ --output impact-report.yaml

# 4. Read impact-report.yaml
# 5. Update test cases ordered by impact (HIGH → MEDIUM → LOW)
# 6. Create new test cases for new features (include source_functions)
# 7. Archive obsolete test cases
# 8. Regenerate metadata
python scripts/generate_metadata.py --source-root {PROJECT_ROOT}/src/ --test-cases-dir {PROJECT_ROOT}/test-cases/
# 9. Append to changelog
```

**Wiki change detection flow (when wiki spec changes):**

```bash
# 1. Activate venv
source .venv/bin/activate

# 2. Check wiki pages for changes (compares cached vs current)
# Cloud:
python scripts/wiki_diff.py \
  --base-url https://domain.atlassian.net \
  --page-ids 12345 67890 \
  --auth-email user@domain.com \
  --auth-token API_TOKEN \
  --test-cases-dir {PROJECT_ROOT}/test-cases/ \
  --output wiki-impact-report.yaml

# Data Center / Server (use --auth-pat instead):
python scripts/wiki_diff.py \
  --base-url https://confluence.company.com \
  --page-ids 12345 67890 \
  --auth-pat YOUR_PAT \
  --test-cases-dir {PROJECT_ROOT}/test-cases/ \
  --output wiki-impact-report.yaml

# 3. Read wiki-impact-report.yaml — shows which pages changed and linked TCs
# 4. Update test cases by impact (HIGH → MEDIUM → LOW)
# 5. Re-fetch updated pages to update cache
python scripts/wiki_fetcher.py --base-url URL --page-ids 12345 --auth-email E --auth-token T --output-dir {PROJECT_ROOT}/test-cases/
# Or with PAT: --auth-pat YOUR_PAT instead of --auth-email/--auth-token
```

**Combined code + wiki impact detection:**

```bash
# Run code detection with wiki report merged in
python scripts/detect_impact.py \
  --test-cases-dir {PROJECT_ROOT}/test-cases/ \
  --git-diff HEAD~1 \
  --source-root {PROJECT_ROOT}/src/ \
  --wiki-changes wiki-impact-report.yaml \
  --output combined-impact-report.yaml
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

### Next Step: Generate Automation Tests

After completing test case generation (or maintenance), use the `e2e-test-automation` skill to convert test cases into executable Playwright tests:

1. Set `automation_status: to_be_automated` on test cases ready for automation
2. Run `e2e-test-automation` — it reads `.md` files and generates `.spec.ts` + POM + fixtures
3. The automation skill updates `automation_status` to `automated` and adds `automation_test_file` to frontmatter

## Test Case Format

Each test case is a **Markdown file with YAML frontmatter** using the **AAA (Arrange-Act-Assert) pattern** (Arrange → Act → Assert sections in the body).

- Readable by all AI agents (Claude, Codex, Gemini, Copilot)
- Renderable on GitHub/GitLab/Bitbucket
- Version-control friendly (clean git diffs)
- Parseable programmatically via YAML frontmatter parsers

See `test-case-template.md` for full template with all fields and examples.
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

**Platform integration notes:**

| Platform | Integration |
| --- | --- |
| **Claude Code** | Place in `.claude/skills/`. Skill loads automatically or invoke via `/e2e-test-design`. |
| **Cursor / Windsurf** | Add skill directory to project context or rules. Follow the 8-phase workflow. |
| **OpenAI Codex / ChatGPT** | Include SKILL.md content in system prompt or as a reference file. |
| **Google Gemini** | Provide SKILL.md as context. Gemini parses Markdown + YAML frontmatter without issues. |
| **GitHub Copilot** | Place test case files in workspace. Reference SKILL.md in prompt context. |
| **Any LLM Agent** | Provide SKILL.md as instructions. The agent reads source code → follows workflow → outputs `.md` test case files. |

**Prompt template for any agent:**

```
You are a QA engineer. Follow the instructions in SKILL.md to generate E2E test cases.

1. Read the codebase in {SOURCE_ROOT}
2. Follow the 8-phase workflow: SETUP → ANALYZE → CLASSIFY → PRIORITIZE → GENERATE → REVIEW → GENERATE METADATA → MAINTAIN
3. Output test cases as Markdown files with YAML frontmatter in {PROJECT_ROOT}/test-cases/ directory
4. Use the AAA pattern (Arrange-Act-Assert) for every test case
5. Run Python scripts for metadata generation and impact detection
```

**Converting test cases to executable Playwright tests:**

Use the companion `e2e-test-automation` skill to generate `.spec.ts` files from these test cases. It reads the `.md` files, generates POM + fixtures + spec files, and maintains 2-way traceability via `automation_test_file` frontmatter field.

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
- Python environment not setup (scripts will fail)
