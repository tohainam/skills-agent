# E2E Test Case Writing

Generate structured E2E test case documentation from **source code**, **Confluence wiki specs**, or **both combined**, with 3-level change detection for ongoing maintenance.

## What This Skill Does

- Reads your **codebase** and/or **Confluence wiki specs** to generate **E2E test case specifications** (Markdown + YAML frontmatter)
- Supports **3 input modes**: codebase only, wiki only, or combined
- Uses the **AAA pattern** (Arrange-Act-Assert) for all test cases
- Provides **3-level impact detection** when code changes: direct file match, transitive dependencies, behavioral fingerprints
- Detects **wiki spec changes** via version tracking and section-level diff
- Produces **documentation**, not executable test code

## Prerequisites

| Requirement     | Version | Check               |
| --------------- | ------- | ------------------- |
| Python          | 3.8+    | `python3 --version` |
| Git             | any     | `git --version`     |
| requests        | 2.31+   | `pip show requests`  |
| beautifulsoup4  | 4.12+   | `pip show beautifulsoup4` |

> **Note:** `requests` and `beautifulsoup4` are only needed for wiki integration. Codebase-only mode requires only PyYAML.

## Quick Start

### 1. Setup Environment

**macOS / Linux:**

```bash
cd {SKILL_ROOT}  # e.g., .claude/skills/e2e-test-design or wherever this skill is stored
bash setup_env.sh
```

**Windows:**

```cmd
cd {SKILL_ROOT}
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

| Platform | How to Start |
| --- | --- |
| **Claude Code** | Place in `.claude/skills/`. Loads automatically or invoke: `/e2e-test-design` |
| **Cursor / Windsurf** | Add skill directory to project rules/context |
| **OpenAI Codex / ChatGPT** | Provide SKILL.md as context, then ask to generate test cases for your codebase |
| **Google Gemini** | Share SKILL.md and source code, then follow the 8-phase workflow |
| **GitHub Copilot** | Reference SKILL.md in your prompt context |
| **Any LLM Agent** | Include SKILL.md content in system prompt or instructions |

## Input Modes

| Mode | Input Sources | When to Use |
| ---- | ------------- | ----------- |
| **Codebase only** | Source code files | No wiki specs available; generate from code analysis |
| **Wiki only** | Confluence wiki specs | Spec-first approach; no codebase access needed |
| **Combined** | Source code + wiki specs | Best coverage; code structure + business requirements |

## Workflow Phases

| Phase | Name                  | What Happens                                                         |
| ----- | --------------------- | -------------------------------------------------------------------- |
| 0     | **CONFIGURE SOURCES** | Select input mode (codebase/wiki/combined)                           |
| 1     | **SETUP**             | Check Python 3.8+, setup venv, install dependencies                  |
| 2     | **ANALYZE**           | Read codebase/wiki structure, map user-facing architecture           |
| 2.5   | **FETCH WIKI**        | Fetch wiki pages, download images, cache locally (wiki modes only)   |
| 3     | **CLASSIFY**          | Identify E2E testable user journeys and flows                        |
| 4     | **PRIORITIZE**        | Risk-based ordering (P0 critical → P3 low)                           |
| 5     | **GENERATE**          | Write test cases using AAA pattern                                   |
| 6     | **REVIEW**            | Validate format, organize files, create traceability                 |
| 7     | **GENERATE METADATA** | Run `generate_metadata.py` for dependency graph + fingerprints       |
| 8     | **MAINTAIN**          | Run `detect_impact.py` / `wiki_diff.py` when changes occur           |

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

# With wiki change report (combined detection)
python scripts/detect_impact.py \
  --test-cases-dir test-cases/ \
  --git-diff HEAD~1 \
  --source-root src/ \
  --wiki-changes wiki-impact-report.yaml \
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

### wiki_fetcher.py

Fetches Confluence wiki pages, downloads images, and caches content locally.

```bash
# Cloud (email + API token):
python scripts/wiki_fetcher.py \
  --base-url https://domain.atlassian.net \
  --page-ids 12345 67890 \
  --auth-email user@domain.com \
  --auth-token API_TOKEN \
  --output-dir test-cases/

# Data Center / Server (Personal Access Token):
python scripts/wiki_fetcher.py \
  --base-url https://confluence.company.com \
  --page-ids 12345 67890 \
  --auth-pat YOUR_PERSONAL_ACCESS_TOKEN \
  --output-dir test-cases/

# Skip image downloads
python scripts/wiki_fetcher.py \
  --base-url https://domain.atlassian.net \
  --page-ids 12345 \
  --auth-email user@domain.com \
  --auth-token API_TOKEN \
  --output-dir test-cases/ \
  --skip-images
```

**Output:**

- `test-cases/_wiki-cache/{page-id}/v{N}.html` — raw storage format
- `test-cases/_wiki-cache/{page-id}/v{N}.md` — converted Markdown
- `test-cases/_wiki-cache/{page-id}/meta.yaml` — version metadata
- `test-cases/_assets/{page-id}/` — downloaded images
- `test-cases/_wiki-sources.yaml` — tracking file for all wiki sources

### wiki_diff.py

Compares cached wiki versions vs current, detects impacted test cases.

```bash
# Cloud (email + API token):
python scripts/wiki_diff.py \
  --base-url https://domain.atlassian.net \
  --page-ids 12345 \
  --auth-email user@domain.com \
  --auth-token API_TOKEN \
  --test-cases-dir test-cases/ \
  --output wiki-impact-report.yaml

# Data Center / Server (Personal Access Token):
python scripts/wiki_diff.py \
  --base-url https://confluence.company.com \
  --page-ids 12345 \
  --auth-pat YOUR_PERSONAL_ACCESS_TOKEN \
  --test-cases-dir test-cases/ \
  --output wiki-impact-report.yaml
```

**Output (YAML):**

```yaml
wiki_impact_summary:
  total_pages_checked: 1
  pages_with_changes: 1
  total_linked_test_cases: 3
  by_impact: { high: 1, medium: 1, low: 1 }

page_results:
  - page_id: "12345"
    title: "Login Specification"
    cached_version: 5
    current_version: 7
    impact_level: high
    reason: "Sections removed: Legacy Auth"
    linked_test_cases: [TC-AUTH-001, TC-AUTH-002]
```

### tc_utils.py

Shared utilities (imported by other scripts, not run directly):

- YAML I/O via PyYAML
- SHA-256 hashing (signature + body)
- Frontmatter parsing
- Import extraction (TypeScript, JavaScript, Python, Go)
- Function extraction (regex + Python `ast`)
- File scanning with language filtering
- Wiki source parsing and lookup

### test_tc_scripts.py

Unit tests for all scripts:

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
{SKILL_ROOT}/e2e-test-design/   # Location depends on platform (see SKILL.md)
  SKILL.md                  # Main skill instructions (8-phase workflow)
  README.md                 # This file
  maintenance-guide.md      # Detailed maintenance workflow + algorithms
  test-case-template.md     # E2E test case template (AAA pattern)
  test-case-schema.yaml     # JSON Schema for frontmatter validation
  requirements.txt          # PyYAML, requests, beautifulsoup4
  setup_env.sh              # Unix venv setup script
  .gitignore                # Excludes .venv/, __pycache__/, _wiki-cache/, _assets/
  .venv/                    # Virtual environment (created by setup_env.sh)
  scripts/
    generate_metadata.py    # Build dependency graph + fingerprints
    detect_impact.py        # 3-level impact detection + wiki merge
    wiki_fetcher.py         # Fetch wiki pages, download images, cache
    wiki_diff.py            # Compare wiki versions, detect impacted TCs
    tc_utils.py             # Shared utilities
    test_tc_scripts.py      # Unit tests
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
  _wiki-sources.yaml            # Wiki page tracking (wiki modes)
  _wiki-cache/                  # Cached wiki content
    {page-id}/
      meta.yaml                 # Page metadata + version info
      v{N}.html                 # Storage format (raw)
      v{N}.md                   # Converted Markdown
  _assets/                      # Downloaded wiki images
    {page-id}/
      image.png
```

## Wiki Integration

### Overview

The wiki integration allows test cases to be generated from Confluence wiki specifications in addition to (or instead of) source code analysis. This is useful for:

- **Spec-first testing**: Generate test cases from product requirements before code exists
- **Combined coverage**: Merge business requirements from wiki with technical analysis from code
- **Change tracking**: Detect when wiki specs change and identify affected test cases

### How It Works

1. **Fetch**: `wiki_fetcher.py` downloads Confluence pages via REST API, converts XHTML storage format to Markdown, downloads images, and caches everything locally
2. **Link**: Test cases reference wiki pages via `wiki_sources` in frontmatter (page_id, title, sections)
3. **Detect**: `wiki_diff.py` compares cached versions with current Confluence versions, identifies section-level changes, and finds linked test cases
4. **Merge**: `detect_impact.py --wiki-changes` combines wiki impact with code impact, taking the maximum severity

### Wiki Change Impact Levels

| Impact | Criteria | Action |
| ------ | -------- | ------ |
| **HIGH** | Sections removed or >30% content changed | Rewrite affected test cases |
| **MEDIUM** | Sections modified | Review and update test cases |
| **LOW** | Only new sections added (existing unchanged) | Consider adding new test cases |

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
