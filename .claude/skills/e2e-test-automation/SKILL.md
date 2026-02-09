---
name: e2e-test-automation
description: "Use to generate Playwright automation tests from E2E test case documentation (test-cases/*.md). Use when test cases have automation_status: to_be_automated. Use after e2e-test-design skill generates or updates test cases. Use to maintain and update automation tests when test cases change. Use to convert manual test specifications into executable Playwright test scripts following AAA pattern."
---

# E2E Automation Test Writing with Playwright

## Overview

Generate executable **Playwright automation tests** from E2E test case documentation produced by the `e2e-test-design` skill.

**Core principle:** Every automation test maps 1:1 to a test case `.md` file. The test case is the source of truth — automation tests are generated FROM it, not the other way around.

**This skill generates executable Playwright test code, not documentation.**

## Critical Rules — READ BEFORE ANYTHING

### Rule 1: NEVER Generate Dummy Code

You MUST read the actual codebase before writing any test code. This means:

- **Read component source files** (`*.tsx`, `*.vue`, `*.html`) for exact button labels, input labels, ARIA roles
- **Read router/route config** for exact URL paths
- **Read API layer** for endpoint URLs and response shapes
- **Read auth config** for authentication mechanism

**If you cannot access the codebase → STOP and ask the user.** Do NOT guess selectors, labels, or paths.

### Rule 2: Comment-First AAA Pattern

**ALWAYS generate step-by-step comments FIRST, then fill code.** Never write Playwright code without a comment trail from the source test case.

Process:
1. Read test case `.md` → extract Arrange/Act/Assert
2. Write all comments mapping each step
3. Verify you have enough codebase info for every step
4. If info is missing for ANY step → **STOP and ask user**
5. Only then: fill Playwright code under each comment

See `references/aaa-pattern.md` for detailed examples and information-sufficiency checklist.

### Rule 3: No Redundant Code

- Only generate test code when you have **complete information** from BOTH the test case AND the codebase
- Do NOT generate POM locators for elements not referenced by any test case
- Do NOT generate POM methods for actions not described in any test case
- Do NOT add "nice to have" assertions beyond what the test case specifies
- Do NOT create helper utilities for one-time operations

### Rule 4: Two Codebases — Know the Difference

You work with TWO separate codebases:

| Codebase | What It Is | Your Responsibility |
|---|---|---|
| **E2E Test Project** | Playwright tests, POM pages, fixtures, config | **Own it** — review, restructure, write code following best practices |
| **Application Codebase** | The system under test (SUT) — source code of the app | **Read only** — extract selectors, routes, auth info. NEVER modify |

**For E2E Test Project:**
- Review existing structure — if it doesn't follow best practices, **restructure first**
- Ensure POM pattern, fixtures, proper directory layout
- Check `playwright.config.ts` for correct settings
- Verify `.gitignore` includes Playwright artifacts

**For Application Codebase:**
- Read to extract: UI labels, ARIA roles, routes, API endpoints, auth flow
- If codebase is not accessible or insufficient → **ASK user** for missing info
- NEVER write test code based on assumptions about the application

### Rule 5: Ask Before Writing

When in doubt, **ASK**. Specifically ask when:

- You can't find the UI element label in the codebase
- The test case step is ambiguous
- You don't know the auth mechanism (SSO, basic, token)
- Route/URL paths are unclear
- Component behavior is unclear (native select vs custom dropdown)
- Test data requirements are not specified

**It is better to ask 5 questions than to write 1 line of wrong code.**

## When to Use

**Use for:**
- Test cases with `automation_status: to_be_automated`
- User requests automation for specific test cases
- Test cases updated by `e2e-test-design` skill need automation sync
- Reviewing and restructuring existing E2E test project code

**Don't use for:**
- Writing test case documentation (use `e2e-test-design`)
- Unit tests or integration tests
- API-only tests without UI interaction
- Test cases that don't exist yet

## References

Detailed Playwright documentation in `references/`:

| Reference | Content |
|---|---|
| `references/aaa-pattern.md` | AAA pattern step-by-step, comment-first process, information sufficiency checklist |
| `references/authentication-sso.md` | Auth strategies, SSO handling, storageState, multi-role, MFA/TOTP |
| `references/locators-and-assertions.md` | Locator priority, role-based locators, web-first assertions, chaining |
| `references/pom-and-fixtures.md` | POM patterns (standard + lazy), fixtures (custom, worker, auto), naming conventions |
| `references/ci-cd-and-retries.md` | GitHub Actions, Docker, retry config, flaky test prevention, .gitignore |

## Integration with e2e-test-design Skill

```
e2e-test-design                    e2e-test-automation
─────────────────                  ───────────────────
Source code / Wiki specs           Test case .md files
        ↓                                 ↓
  Analyze & classify               Detect & filter
        ↓                                 ↓
  Generate .md test cases ──────→  Generate .spec.ts tests
        ↓                                 ↓
  Maintain on changes ───────────→ Maintain on .md changes
```

**Shared artifacts:**

| Artifact | Owner | Consumer |
|---|---|---|
| `test-cases/*.md` | e2e-test-design | e2e-test-automation (reads) |
| `automation_status` field | Both | Both |
| `automation_test_file` field | e2e-test-automation | e2e-test-design |
| `.spec.ts` test files | e2e-test-automation | CI/CD |

## Output Structure

All Playwright configuration and dependencies are installed at **project root**. Test code lives under the `testDir` specified in `playwright.config.ts`.

```
{PROJECT_ROOT}/
  package.json                   ← @playwright/test as devDependency
  playwright.config.ts           ← testDir points to tests/e2e
  .gitignore                     ← Includes Playwright artifacts
  tests/e2e/                     ← testDir (configurable)
    fixtures/
      base.fixture.ts            ← Custom test.extend() with POM fixtures
    pages/
      {module}.page.ts           ← POM page class per module
    {module}/
      {TC-ID}.spec.ts            ← One spec file per test case
```

## Quick Reference

| Action | Approach |
|---|---|
| **Generate tests** | Phase 0-5: Detect → Filter → Setup → **Discover Selectors → Coverage Gate** → Generate → Link |
| **Maintain tests** | Phase 6: Detect drift → Classify → Smart merge → Report |
| **Filter test cases** | Only `automation_status: to_be_automated` |
| **Link test ↔ TC** | `@testcase` annotation + `automation_test_file` frontmatter |

## Core Workflow

```dot
digraph e2e_writing {
    rankdir=TB;
    detect [label="0. DETECT PROJECT\nFind playwright.config\nReview E2E structure", shape=box, style=filled, fillcolor="#f0e6ff"];
    filter [label="1. FILTER TEST CASES\nOnly to_be_automated\nConfirm with user", shape=box, style=filled, fillcolor="#ffe6e6"];
    setup [label="2. SETUP PLAYWRIGHT\nInstall + .gitignore\nCreate fixtures + POM", shape=box, style=filled, fillcolor="#e8f4fd"];
    codebase [label="3. DISCOVER SELECTORS\nMode A: Source Code\nMode B: Live UI\nMode C: Blind → Skeleton", shape=box, style=filled, fillcolor="#ffeedd"];
    gate [label="COVERAGE GATE\n>80% → Full code\n50-80% → Partial\n<50% → Skeleton only", shape=diamond, style=filled, fillcolor="#ffcccc"];
    generate [label="4. GENERATE TESTS\nComments first → Code\nASK if info missing", shape=box, style=filled, fillcolor="#ccffcc"];
    link [label="5. LINK + STATUS\nAnnotations + frontmatter\nto_be_automated → automated", shape=box, style=filled, fillcolor="#fff4cc"];
    maintain [label="6. MAINTAIN\nDetect drift → Smart merge", shape=box, style=filled, fillcolor="#ffffcc"];

    detect -> filter -> setup -> codebase -> gate -> generate -> link;
    link -> maintain [label="ongoing"];
    maintain -> generate [label="test case\nchanged"];
}
```

---

### Phase 0: DETECT PROJECT — Find and Review E2E Structure

**Goal:** Understand the project's Playwright setup and review existing E2E test code quality.

#### Step 1: Find playwright.config

Search for `playwright.config.*` in project root. Extract: `testDir`, `baseURL`, `projects`, `use.trace`.

**If NOT found:** Proceed to Phase 2 for setup.

#### Step 2: Review Existing E2E Structure

If E2E tests already exist, review against best practices:

- [ ] POM pattern used (pages/ directory with page classes)?
- [ ] Custom fixtures in fixtures/ directory?
- [ ] Locators use `getByRole`, `getByLabel` (not CSS selectors)?
- [ ] Web-first assertions (not manual `isVisible()` checks)?
- [ ] Test isolation (no shared mutable state)?
- [ ] `.gitignore` includes Playwright artifacts?

**If structure doesn't follow best practices → restructure first.** Report to user what needs to change and get approval before proceeding.

#### Step 3: Read Application Codebase

Read the application source code to understand:

- UI component library (Material UI, Ant Design, custom, etc.)
- Routing mechanism and route paths
- Authentication flow (SSO, basic, token-based)
- State management pattern

**Record findings for use in Phase 4.**

---

### Phase 1: FILTER TEST CASES — Select Tests to Automate

**Goal:** Identify test cases with `automation_status: to_be_automated` and confirm with user.

1. Scan `test-cases/` for `.md` files with YAML frontmatter
2. Filter: only `automation_status: to_be_automated`
3. Display candidate list to user

**STOP and wait for user confirmation before proceeding.**

---

### Phase 2: SETUP PLAYWRIGHT — Install and Configure

**Goal:** Ensure Playwright is installed with proper configuration at project root.

**IMPORTANT:** All Playwright configuration and dependencies are installed at **project root** (where `package.json` lives), NOT inside a test subdirectory. The `testDir` in `playwright.config.ts` points to the test directory.

#### Step 1: Check for existing package.json at root

1. Look for `package.json` at project root
2. If **not exists** → `npm init -y` at project root first
3. If **exists** → proceed to install

#### Step 2: Install (if needed)

Run from **project root**:

```bash
npm install -D @playwright/test typescript @types/node
npx playwright install chromium --with-deps
```

#### Step 3: Create or update .gitignore

**MANDATORY — do this FIRST before any other file generation.**

1. Check if `.gitignore` exists at project root
2. If **not exists** → create it with the full template below
3. If **exists** → check for missing entries, append only what's missing

**Full .gitignore template** (generate this file if not exists):

```gitignore
# Dependencies
node_modules/

# Playwright
/test-results/
/playwright-report/
/blob-report/
/playwright/.cache/
/playwright/.auth/

# Python
__pycache__/
*.pyc
*.pyo
.venv/
*.egg-info/

# OS
.DS_Store
Thumbs.db

# IDE
.vscode/
.idea/
*.swp
*.swo
```

**After creating/updating, verify** `node_modules/` is not tracked:

```bash
git status node_modules/ 2>/dev/null
```

#### Step 4: Create playwright.config.ts at project root

Ask user for `baseURL`, then create config **at project root** with `testDir` pointing to test directory. See `references/ci-cd-and-retries.md` for full config example.

```typescript
// playwright.config.ts — at PROJECT ROOT
export default defineConfig({
  testDir: './tests/e2e',  // ← Points to test directory
  // ... rest of config
});
```

#### Step 5: Create directory structure

```bash
mkdir -p tests/e2e/fixtures
mkdir -p tests/e2e/pages
```

#### Step 6: Create base fixture file

See `templates/fixture-template.md` for template.

---

### Phase 3: DISCOVER SELECTORS — Know Your UI Before Writing Code

**Goal:** Obtain REAL, VERIFIED selectors for every UI element in the test cases. This phase determines the output quality of Phase 4.

**This phase is MANDATORY and BLOCKING. You CANNOT skip to code generation.**

#### Step 1: Determine Discovery Mode

| Mode | Condition | Output Quality |
|---|---|---|
| **A: Source Code** | App codebase accessible (same repo, provided by user) | Best — exact selectors from source |
| **B: Live UI** | App running + browser MCP tools available | Good — selectors from DOM inspection |
| **C: Blind** | Neither source code nor running UI | Minimum — **comment skeleton ONLY** |

**How to determine:**

1. Check if app source code exists in project or adjacent directories (search for `*.tsx`, `*.vue`, `*.html` outside test directories)
2. If not found → ask user: "Where is the application codebase? Can it be accessed?"
3. If no codebase → check if browser automation tools are available (e.g., Playwright MCP, browser DevTools, or any tool that can inspect live DOM) AND app is running
4. If neither → **Mode C. STOP generating executable code.**

#### Mode A: Source Code Access

Read the application source code to extract exact selectors:

1. **Component files** (`*.tsx`, `*.vue`, `*.html`):
   - Button text/labels, ARIA roles, `data-testid` attributes
   - Component library (MUI, Ant Design, custom) → affects interaction patterns
   - Dropdown type (native `<select>` vs headless UI vs custom)
   - Date picker type (native `<input type="date">` vs library component)
   - Dialog/modal implementation (title prop, close button pattern)
2. **Router config** → exact URL paths for `page.goto()`
3. **Auth mechanism** → SSO, JWT, session-based
4. **API layer** → endpoints for `waitForResponse()`

#### Mode B: Live UI Inspection

Connect to the running application via browser tools:

1. **Navigate** to relevant pages using browser MCP tools
2. **Take snapshots/screenshots** to see current UI state
3. **Inspect elements** — find labels, roles, testids from actual DOM
4. **Test selectors** — try `getByRole()` calls against live page
5. **Record interactions** — discover dropdown/datepicker/dialog behavior

#### Mode C: Blind — Comment Skeleton ONLY

**You CANNOT generate executable Playwright code in this mode.**

Output rules:
- Spec files: **step-by-step comments ONLY** — NO Playwright API calls
- Every element: `// TODO: [SELECTOR NEEDED] — describe element`
- Every unclear interaction: `// TODO: [INTERACTION NEEDED] — describe uncertainty`
- POM page: method signatures with empty bodies + TODO markers
- **Explicitly tell user** what info is needed to proceed

**Example Mode C spec:**

```typescript
test('Create new campaign', async ({ campaignPage, page }) => {
  // Step 1: Click "Create campaign" button (top-right of list screen)
  // TODO: [SELECTOR NEEDED] — Button "Create campaign", need to confirm label/role

  // Step 2: Verify "Create campaign" popup is displayed
  // TODO: [SELECTOR NEEDED] — Dialog element, need to know title attribute

  // Step 3: Enter "Campaign Test 01/2026" in "Campaign name" textbox
  // TODO: [SELECTOR NEEDED] — Input field, need to know label or placeholder

  // Step 4: Select start date 15/02/2026
  // TODO: [SELECTOR NEEDED] — DatePicker component
  // TODO: [INTERACTION NEEDED] — Native input (fill) or custom component (click sequence)?

  // ASSERT: Campaign appears in the list
  // TODO: [SELECTOR NEEDED] — Table row / list item locator
});
```

**Example Mode C POM:**

```typescript
export class CampaignPage {
  readonly page: Page;
  constructor(page: Page) { this.page = page; }

  async goto() {
    // TODO: [ROUTE NEEDED] — campaign list URL path?
  }

  async openCreateDialog() {
    // TODO: [SELECTOR NEEDED] — "Create campaign" button
  }

  async fillCampaignName(name: string) {
    // TODO: [SELECTOR NEEDED] — "Campaign name" input
  }
}
```

#### Step 2: Build Selector Map

For EVERY UI element referenced in filtered test cases, fill this table:

| Element (from test case) | Verified Selector | Source | Status |
|---|---|---|---|
| Button "Create campaign" | `getByRole('button', { name: '...' })` | `src/Campaign.tsx:42` | verified |
| Input "Campaign name" | `getByLabel('...')` | live DOM inspection | verified |
| DatePicker "Start date" | — | — | **MISSING** |

**Present this table to the user** so they can see what's verified and what's missing.

#### Step 3: Coverage Gate

Count verified vs missing selectors:

| Coverage | Action |
|---|---|
| **>80% verified** | Proceed to Phase 4 full generation |
| **50-80% verified** | Partial generation: code for verified + `// TODO` for missing. ASK user for missing. |
| **<50% verified** | Mode C skeleton ONLY. Present skeleton + ask user. |
| **0% verified** | **STOP completely.** Ask user for codebase access or running UI URL. |

**This gate is HARD. Do NOT proceed past it without meeting the threshold.**

---

### Phase 4: GENERATE TESTS — Comment-First Code Generation

**Goal:** Convert test case `.md` files into `.spec.ts` files using VERIFIED selectors from Phase 3.

#### Phase 4 GATE — Mandatory Check Before Writing

**STOP. Before writing ANY code, verify:**

1. Phase 3 selector map exists with coverage percentage
2. Coverage meets threshold for output mode (see Phase 3 Step 3)
3. User has been shown the selector map and confirmed

**If gate fails → do NOT generate code. Go back to Phase 3 or ASK user.**

**Output mode decision:**

| Phase 3 Coverage | Phase 4 Output |
|---|---|
| >80% verified | **Full generation** — complete POM + spec files with real Playwright code |
| 50-80% verified | **Partial generation** — code where verified, `// TODO` where missing |
| <50% verified | **Skeleton only** — comments + TODOs, no executable Playwright calls |
| 0% | **NOTHING** — ask user for access first |

**Process per module (full/partial mode only):**

```
4.1: Analyze test cases → cross-reference with Phase 3 selector map
4.2: Generate POM page class (locators from VERIFIED selector map only)
4.3: Update base fixture with new POM
4.4: Generate spec files using comment-first AAA pattern
```

#### Phase 4.1: Analyze Test Cases Per Module

For each module, read ALL test cases and cross-reference with Phase 3 selector map. Flag any element without a verified selector.

#### Phase 4.2: Generate POM Page Class

- Locators MUST come from actual codebase reading (Phase 3)
- Only include locators needed by the filtered test cases
- See `references/pom-and-fixtures.md` for patterns
- See `templates/pom-page-template.md` for template

**Locator mapping rules:**

| Test Case Element | Playwright Locator |
|---|---|
| Button "Create campaign" | `page.getByRole('button', { name: 'Create campaign' })` |
| Textbox "Campaign name" | `page.getByLabel('Campaign name')` |
| Dialog "Create campaign" | `page.getByRole('dialog', { name: 'Create campaign' })` |
| Dropdown "Related booking" | Read codebase: native `<select>` → `selectOption`, custom → `fill+click` |

**If exact locator is uncertain:** Do NOT use `getByTestId` as silent fallback. **ASK the user** or read more source code.

#### Phase 4.3: Update Base Fixture

Add imports and fixture definitions for new POM pages.

#### Phase 4.4: Generate Spec Files (Comment-First)

**CRITICAL: Follow comment-first process from `references/aaa-pattern.md`.**

1. Write ALL comments first from test case steps
2. Verify every comment has matching codebase info
3. If any info missing → **STOP, ASK user**
4. Fill Playwright code under each comment

**Step Mapping Reference:**

| Test Case Verb | Playwright Code |
|---|---|
| **Navigate** to URL | `await page.goto('/path')` or POM `goto()` |
| **Click** button "X" | `await page.getByRole('button', { name: 'X' }).click()` |
| **Enter/Fill** text "Y" | `await page.getByLabel('Y').fill('value')` |
| **Select** from dropdown | Read codebase for type: `selectOption` or `fill+click` |
| **Select** date | Read codebase: native date input → `fill`, custom picker → interact |
| **Upload** file | `await page.getByLabel('Upload').setInputFiles('path')` |
| **Verify** visible | `await expect(locator).toBeVisible()` |
| **Verify** text | `await expect(locator).toHaveText('expected')` |
| **Verify** NOT visible | `await expect(locator).not.toBeVisible()` |
| **Verify** count | `await expect(locator).toHaveCount(N)` |

**Content hash:** Compute SHA-256 of test case body (after YAML frontmatter), take first 16 chars. Include in spec header for maintenance drift detection.

See `templates/spec-file-template.md` for full template with smart merge markers.

---

### Phase 5: LINK + UPDATE STATUS

**Goal:** Create 2-way traceability and finalize.

1. Verify `@testcase` annotation in `.spec.ts` matches test case `id`
2. Update test case frontmatter: `automation_status: automated`, `automation_test_file: {path}`
3. Output generation summary table

---

### Phase 6: MAINTAIN — Update Tests on Changes

See `maintenance-guide.md` for complete maintenance workflow.

**Overview:**

```
6.1: DETECT DRIFT    — Hash comparison
6.2: CLASSIFY        — What changed (steps, data, assertions, metadata)
6.3: SMART MERGE     — Re-generate between markers, preserve custom code
6.4: UPDATE LINKS    — Re-sync annotations
6.5: REPORT          — Output maintenance summary
```

---

## Template Files

| Template | Purpose |
|---|---|
| `templates/pom-page-template.md` | POM page class structure |
| `templates/fixture-template.md` | Base fixture extending test |
| `templates/spec-file-template.md` | Test spec with smart merge markers |

## Multi-Agent Compatibility

This skill produces **Playwright test code** (.spec.ts, POM pages, fixtures) following standard patterns. The SKILL.md instructions work with any AI coding agent.

**Design principles for cross-agent compatibility:**

- All instructions use imperative, step-by-step language (no platform-specific invocations)
- Templates use standard TypeScript/Playwright patterns
- No proprietary APIs or platform-specific dependencies
- Browser automation discovery (Phase 3) is described generically — works with any tool that can inspect DOM

**Platform integration notes:**

| Platform | Integration |
| --- | --- |
| **Claude Code** | Place in `.claude/skills/`. Loads automatically or invoke via `/e2e-test-automation`. |
| **Cursor / Windsurf** | Add skill directory to project rules/context. Follow the 6-phase workflow. |
| **OpenAI Codex / ChatGPT** | Include SKILL.md as context. Provide test case `.md` files and codebase access. |
| **Google Gemini** | Provide SKILL.md as context. Gemini follows the comment-first AAA pattern. |
| **GitHub Copilot** | Place test case files in workspace. Reference SKILL.md in prompt context. |
| **Any LLM Agent** | Provide SKILL.md as instructions. Agent reads test cases + codebase → generates Playwright tests. |

**Prompt template for any agent:**

```
You are a QA automation engineer. Follow the instructions in SKILL.md to generate Playwright E2E tests.

1. Read test cases in {PROJECT_ROOT}/test-cases/ (filter by automation_status: to_be_automated)
2. Read the application codebase to discover real selectors
3. Follow the 6-phase workflow: DETECT → FILTER → SETUP → DISCOVER SELECTORS → GENERATE → LINK
4. Output Playwright tests using the comment-first AAA pattern
5. Never guess selectors — read codebase or ask user
```

## Common Mistakes

| Mistake | Fix |
|---|---|
| Generating code without reading codebase | **Rule 1** — Read codebase FIRST |
| Using CSS selectors `.btn-primary` | Use `getByRole`, `getByLabel` from actual UI |
| Guessing selectors | Phase 3 coverage gate — STOP if <50% verified |
| Generating code without UI access | Mode C skeleton only — comments + TODOs, no Playwright calls |
| Skipping coverage gate | Phase 4 GATE is HARD — must check selector map before any code |
| Skipping comments, writing code directly | **Rule 2** — Comment-first ALWAYS |
| Manual `waitForTimeout()` | Web-first assertions: `await expect(locator).toBeVisible()` |
| Adding "extra" test assertions | **Rule 3** — Only what test case specifies |
| Generating tests without enough info | **Rule 5** — ASK before writing |
| Missing `.gitignore` for Playwright | Add in Phase 2 setup |
| Modifying application source code | **Rule 4** — Read-only for app codebase |
| Not reviewing existing E2E structure | Phase 0 Step 2 — review and restructure |

## Red Flags — STOP and Ask User

- **Phase 3 skipped or incomplete** → you are about to generate dummy code. STOP.
- **No source code AND no browser access** → Mode C only, skeleton output
- **Selector map has <50% coverage** → do NOT write executable Playwright code
- Test case has no clear Act steps → cannot generate test body
- Cannot find UI element in codebase → selector is unknown
- Multiple test cases have identical steps → may indicate duplicate TCs
- POM exceeds 500 lines → needs splitting
- Generated test has no assertions → Assert section empty
- Auth mechanism is unclear → cannot set up auth properly
- More than 2 locators would need `getByTestId` → app may lack accessibility
