# Codebase to E2E Test Cases

Generate structured E2E test case documentation from source code, with 3-level change detection for ongoing maintenance.

## What This Skill Does

- Reads your codebase and generates **E2E test case specifications** (Markdown + YAML frontmatter)
- Uses the **AAA pattern** (Arrange-Act-Assert) for all test cases
- Provides **3-level impact detection** when code changes: direct file match, transitive dependencies, behavioral fingerprints
- Produces **documentation**, not executable test code

## Prerequisites

| Requirement | Version | Check               |
| ----------- | ------- | ------------------- |
| Python      | 3.8+    | `python3 --version` |
| Git         | any     | `git --version`     |

## Quick Start

### 1. Setup Environment

**macOS / Linux:**

```bash
cd .claude/skills/codebase-to-e2e-test-cases
bash setup_env.sh
```

**Windows:**

```cmd
cd .claude\skills\codebase-to-e2e-test-cases
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Verify Installation

```bash
source .venv/bin/activate   # macOS/Linux
python -c "import yaml; print(yaml.__version__)"
# Expected: 6.0 or higher
```

### 3. Generate Test Cases

Follow the 8-phase workflow documented in SKILL.md:

```
SETUP → ANALYZE → CLASSIFY → PRIORITIZE → GENERATE → REVIEW → GENERATE METADATA → MAINTAIN
```

**How to use with your AI agent:**

| Platform                   | How to Start                                                                   |
| -------------------------- | ------------------------------------------------------------------------------ |
| **Claude Code**            | The skill loads automatically. Or invoke: `/codebase-to-e2e-test-cases`           |
| **OpenAI Codex / ChatGPT** | Provide SKILL.md as context, then ask to generate test cases for your codebase |
| **Google Gemini**          | Share SKILL.md and source code, then follow the 8-phase workflow               |
| **GitHub Copilot**         | Reference SKILL.md in your prompt context                                      |
| **Any LLM Agent**          | Include SKILL.md content in system prompt or instructions                      |

## Workflow Phases

| Phase | Name                  | What Happens                                                         |
| ----- | --------------------- | -------------------------------------------------------------------- |
| 1     | **SETUP**             | Check Python 3.8+, setup venv, install PyYAML                        |
| 2     | **ANALYZE**           | Read codebase structure, map user-facing architecture                |
| 3     | **CLASSIFY**          | Identify E2E testable user journeys and flows                        |
| 4     | **PRIORITIZE**        | Risk-based ordering (P0 critical → P3 low)                           |
| 5     | **GENERATE**          | Write test cases using AAA pattern                                   |
| 6     | **REVIEW**            | Validate format, organize files, create traceability                 |
| 7     | **GENERATE METADATA** | Run `generate_metadata.py` for dependency graph + fingerprints       |
| 8     | **MAINTAIN**          | Run `detect_impact.py` when code changes, update affected test cases |

## Test Case Format

Each test case is a Markdown file with YAML frontmatter:

```markdown
---
id: TC-CHECKOUT-001
title: Complete checkout with credit card payment
suite: checkout
priority: P0
tags: [smoke, critical-path]
preconditions:
  - User is logged in
  - Cart contains 1 item
source_files:
  - src/pages/Checkout.tsx
  - src/services/paymentService.ts
source_functions:
  - file: src/services/paymentService.ts
    function: processPayment
    signature_hash: "a1b2c3d4"
postconditions:
  - Order is created with status "completed"
---

## Description

Validates checkout from cart review through payment confirmation.

## Arrange (Preconditions & Test Data)

**Initial State:**

- User "buyer@example.com" is authenticated
- Cart: Wireless Mouse, Qty: 1, $50.00

**Test Data:**

- Credit Card: 4242 4242 4242 4242, Exp: 12/28, CVC: 123

## Act (Test Steps)

1. **Navigate** to `/checkout`
2. **Verify** cart summary displays correct items and total
3. **Enter** shipping address
4. **Click** "Continue to Payment"
5. **Enter** payment details
6. **Click** "Place Order"

## Assert (Expected Results)

- [ ] Confirmation page displays with order number
- [ ] Order total matches $50.00
- [ ] Order appears in order history with status "completed"
- [ ] Confirmation email sent
```

## Scripts

All scripts require the virtual environment to be active (`source .venv/bin/activate`).

### generate_metadata.py

Scans source code to build dependency graph and function fingerprints.

```bash
# Generate both metadata files
python scripts/generate_metadata.py \
  --source-root src/ \
  --test-cases-dir test-cases/

# Only dependency graph
python scripts/generate_metadata.py \
  --source-root src/ \
  --test-cases-dir test-cases/ \
  --only graph

# Only fingerprints
python scripts/generate_metadata.py \
  --source-root src/ \
  --test-cases-dir test-cases/ \
  --only fingerprints

# Filter by language
python scripts/generate_metadata.py \
  --source-root src/ \
  --test-cases-dir test-cases/ \
  --languages ts,py
```

**Output:**

- `test-cases/_dependency-graph.yaml` — import relationships (Level 2 detection)
- `test-cases/_fingerprints.yaml` — function signature + body hashes (Level 3 detection)

### detect_impact.py

Identifies which test cases are affected by code changes using 3-level detection.

```bash
# Detect impact from git changes
python scripts/detect_impact.py \
  --test-cases-dir test-cases/ \
  --git-diff HEAD~1 \
  --source-root src/

# Detect from explicit file list
python scripts/detect_impact.py \
  --test-cases-dir test-cases/ \
  --changed-files src/auth/login.ts src/models/User.ts

# Output to file
python scripts/detect_impact.py \
  --test-cases-dir test-cases/ \
  --git-diff main \
  --output impact-report.yaml
```

**Output (YAML):**

```yaml
detection_summary:
  total_changed_files: 5
  total_impacted_test_cases: 8
  by_impact: { high: 2, medium: 3, low: 2, none: 1 }

impacted_test_cases:
  - test_case: TC-AUTH-001
    impact_level: high
    reason: "Function signature changed: authenticateUser"
    detection_level: 1
```

**Staleness detection:** When using `--git-diff`, the script warns if metadata files are older than the commit being compared against.

### tc_utils.py

Shared utilities (imported by other scripts, not run directly):

- YAML I/O via PyYAML
- SHA-256 hashing (signature + body)
- Frontmatter parsing
- Import extraction (TypeScript, JavaScript, Python, Go)
- Function extraction (regex + Python `ast`)
- File scanning with language filtering

### test_tc_scripts.py

Unit tests for all scripts (41 tests):

```bash
python scripts/test_tc_scripts.py -v
```

## 3-Level Change Detection

```
Level 1 (Direct):     changed file → test cases referencing that file
Level 2 (Transitive): changed file → importers (max 2 hops) → test cases
Level 3 (Behavioral): compare function signature + body hash → classify severity
```

| Level       | Input                         | Detection                      |
| ----------- | ----------------------------- | ------------------------------ |
| **Level 1** | `source_files` in frontmatter | Direct file match              |
| **Level 2** | `_dependency-graph.yaml`      | Import chain (max 2 hops)      |
| **Level 3** | `_fingerprints.yaml`          | Signature/body hash comparison |

| Impact Level | Criteria                               | Action                                |
| ------------ | -------------------------------------- | ------------------------------------- |
| **HIGH**     | Function signature changed             | Rewrite test steps + expected results |
| **MEDIUM**   | Function body changed (same signature) | Review expected results               |
| **LOW**      | Only transitive dependency changed     | Verify still valid                    |
| **NONE**     | No behavioral change                   | Update `content_hash` only            |

**Graceful degradation:**

| Condition                   | Behavior                                      |
| --------------------------- | --------------------------------------------- |
| No `_dependency-graph.yaml` | Skips Level 2, runs Level 1 + 3 only          |
| No `_fingerprints.yaml`     | Level 3 defaults all to MEDIUM                |
| Stale metadata              | Warns to stderr, continues with existing data |

## File Structure

```
.claude/skills/codebase-to-e2e-test-cases/
  SKILL.md                  # Main skill instructions (8-phase workflow)
  README.md                 # This file
  maintenance-guide.md      # Detailed maintenance workflow + algorithms
  test-case-template.md     # E2E test case template (AAA pattern)
  test-case-schema.yaml     # JSON Schema for frontmatter validation
  requirements.txt          # PyYAML>=6.0
  setup_env.sh              # Unix venv setup script
  .gitignore                # Excludes .venv/, __pycache__/
  .venv/                    # Virtual environment (created by setup_env.sh)
  scripts/
    generate_metadata.py    # Build dependency graph + fingerprints
    detect_impact.py        # 3-level impact detection
    tc_utils.py             # Shared utilities
    test_tc_scripts.py      # Unit tests (41 tests)
    __init__.py             # Package marker
```

**Generated output (in your project):**

```
test-cases/
  {module}/
    TC-{MODULE}-001-{slug}.md   # Test case files
    TC-{MODULE}-002-{slug}.md
  _dependency-graph.yaml        # Import relationships (cache)
  _fingerprints.yaml            # Function hashes (cache)
  _traceability.yaml            # Source ↔ test case mapping
  _coverage-summary.md          # Coverage overview table
  _changelog.md                 # Maintenance audit trail
```

## Supported Languages

| Language                | Import Patterns                                | Function Extraction                  |
| ----------------------- | ---------------------------------------------- | ------------------------------------ |
| TypeScript / JavaScript | `import from`, `require()`, dynamic `import()` | `function`, `const =`, class methods |
| Python                  | `import`, `from...import`                      | `def` (uses `ast` module)            |
| Go                      | `import "..."`, `import (...)`                 | `func`, `func (receiver)`            |

## Maintenance Workflow

After code changes:

```bash
# 1. Activate venv
source .venv/bin/activate

# 2. Detect impacted test cases
python scripts/detect_impact.py \
  --test-cases-dir test-cases/ \
  --git-diff HEAD~1 \
  --source-root src/ \
  --output impact-report.yaml

# 3. Review impact-report.yaml
# 4. Update test cases (HIGH → MEDIUM → LOW priority)
# 5. Create new test cases for new features
# 6. Archive obsolete test cases

# 7. Regenerate metadata
python scripts/generate_metadata.py \
  --source-root src/ \
  --test-cases-dir test-cases/

# 8. Append to _changelog.md
```

For large change sets (15+ files), see `maintenance-guide.md` for chunked processing strategies.

## Related Files

| File                    | Purpose                                                          |
| ----------------------- | ---------------------------------------------------------------- |
| `SKILL.md`              | Complete skill instructions — read by any AI agent               |
| `maintenance-guide.md`  | Detailed algorithms, workflows, and practical agent instructions |
| `test-case-template.md` | Full + minimal E2E test case templates with examples             |
| `test-case-schema.yaml` | JSON Schema for validating test case YAML frontmatter            |
