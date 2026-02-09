# AAA Pattern — Arrange-Act-Assert for Playwright

## Overview

The AAA (Arrange-Act-Assert) pattern structures each test into 3 clear phases. In Playwright E2E automation, this pattern maps directly from test case documentation to executable code.

**Core principle:** Write step-by-step comments FIRST (from test case), then fill in code. Never generate code without a clear comment trail from the source test case.

## The 3 Phases

### Arrange — Setup Preconditions

Set up everything the test needs before the main action:

- Navigate to the correct page
- Authenticate (via storageState or login flow)
- Create required test data
- Set application state (select options, fill prerequisite forms)

**Maps from:** Test case `Arrange` / `Preconditions` section

```typescript
test.beforeEach(async ({ campaignPage }) => {
  // Arrange: User is logged in and on the campaign list page
  await campaignPage.goto();
});
```

### Act — Perform User Actions

Execute the steps described in the test case:

- Click buttons, fill forms, select options
- Multi-step workflows (open dialog → fill → submit)
- Each step maps to one test case action item

**Maps from:** Test case `Act` / `Steps` section

```typescript
// Act Step 1: Click "Create campaign" button
await campaignPage.clickCreateButton();

// Act Step 2: Fill campaign name
await campaignPage.fillName('Campaign Test 01/2026');

// Act Step 3: Select related booking
await campaignPage.selectBooking('Booking A');

// Act Step 4: Click "Complete" to submit
await campaignPage.clickComplete();
```

### Assert — Verify Expected Results

Check that the system responded correctly:

- Verify elements are visible/hidden
- Verify text content matches
- Verify navigation happened
- Verify data was created/updated

**Maps from:** Test case `Assert` / `Expected Results` section

```typescript
// Assert: Success message is displayed
await expect(page.getByText('Campaign created successfully')).toBeVisible();

// Assert: New campaign appears in the list
await expect(campaignPage.campaignList).toContainText('Campaign Test 01/2026');
```

## Comment-First Generation Process

**CRITICAL RULE: Generate comments BEFORE code. If information is missing, STOP and ask — do NOT generate placeholder code.**

### Step 1: Extract AAA Structure from Test Case

Read the test case `.md` file and map each section:

```typescript
test.describe('TC-CAMP-001: Create new campaign successfully', () => {

  // ── ARRANGE ─────────────────────────────────────────
  test.beforeEach(async ({ campaignPage }) => {
    // Precondition 1: User is logged in with admin role
    // Precondition 2: User is on campaign list page (/campaigns)
    // Precondition 3: At least one booking exists in the system
  });

  test('Create new campaign with complete information', async ({ campaignPage, page }) => {

    // ── ACT ─────────────────────────────────────────────
    // Step 1: Click "Create campaign" button on the campaign list
    //   → Verify: "Create campaign" dialog opens
    // Step 2: Enter campaign name "Campaign Test 01/2026"
    // Step 3: Select start date "01/03/2026"
    // Step 4: Select end date "31/03/2026"
    // Step 5: Select related booking "Booking A" from dropdown
    // Step 6: Add notes "Test campaign notes"
    // Step 7: Click "Complete" button to submit

    // ── ASSERT ──────────────────────────────────────────
    // Expected 1: Success notification "Campaign created successfully" is visible
    // Expected 2: Dialog closes automatically
    // Expected 3: Campaign list contains new entry "Campaign Test 01/2026"
    // Expected 4: Campaign status shows "Active"
  });
});
```

### Step 2: Verify Information Sufficiency

Before writing any Playwright code, check:

| Check | Action if Missing |
|---|---|
| Exact button/label text | Read codebase for actual UI labels. If not accessible, **ASK user** |
| URL path for navigation | Read `router` config or codebase. If not accessible, **ASK user** |
| Dropdown behavior (native vs searchable) | Read component source. If not accessible, **ASK user** |
| Form field types (date picker, text, select) | Read component source. If not accessible, **ASK user** |
| API response patterns (for waitFor) | Read API code or network tab. If not accessible, **ASK user** |
| Authentication flow (SSO, basic, token) | Read auth config. If not accessible, **ASK user** |

**STOP RULE:** If more than 2 items above are missing, do NOT proceed. Ask user for codebase access or information.

### Step 3: Fill Code Under Comments

Only after verifying sufficient information, fill in Playwright code under each comment:

```typescript
test('Create new campaign with complete information', async ({ campaignPage, page }) => {

    // ── ACT ─────────────────────────────────────────────

    // Step 1: Click "Create campaign" button on the campaign list
    await campaignPage.createButton.click();
    //   → Verify: "Create campaign" dialog opens
    await expect(campaignPage.createDialog).toBeVisible();

    // Step 2: Enter campaign name "Campaign Test 01/2026"
    await campaignPage.nameInput.fill('Campaign Test 01/2026');

    // Step 3: Select start date "01/03/2026"
    await campaignPage.startDateInput.fill('01/03/2026');

    // Step 4: Select end date "31/03/2026"
    await campaignPage.endDateInput.fill('31/03/2026');

    // Step 5: Select related booking "Booking A" from dropdown
    await campaignPage.selectBooking('Booking A');

    // Step 6: Add notes "Test campaign notes"
    await campaignPage.notesInput.fill('Test campaign notes');

    // Step 7: Click "Complete" button to submit
    await campaignPage.completeButton.click();

    // ── ASSERT ──────────────────────────────────────────

    // Expected 1: Success notification "Campaign created successfully" is visible
    await expect(page.getByText('Campaign created successfully')).toBeVisible();

    // Expected 2: Dialog closes automatically
    await expect(campaignPage.createDialog).not.toBeVisible();

    // Expected 3: Campaign list contains new entry "Campaign Test 01/2026"
    await expect(campaignPage.campaignList).toContainText('Campaign Test 01/2026');

    // Expected 4: Campaign status shows "Active"
    await expect(page.getByRole('cell', { name: 'Active' })).toBeVisible();
});
```

## Information Gathering Rules

### What to Read from Codebase

| Information Needed | Where to Find |
|---|---|
| UI element labels/text | Component source (`*.tsx`, `*.vue`, `*.html`) |
| URL routes | Router config (`router.ts`, `routes.ts`, `App.tsx`) |
| Form field types | Component source, UI library usage |
| API endpoints | API layer (`api/*.ts`, `services/*.ts`) |
| Auth mechanism | Auth config, middleware, login component |
| Data models | Types/interfaces, API response shapes |

### What to Ask User

- Application baseURL for testing
- Test user credentials or auth setup
- Environment-specific configuration
- Business rules not clear from code
- Acceptance criteria clarification
- Which browsers to target

## Anti-Patterns

| Anti-Pattern | Correct Approach |
|---|---|
| Generate code without reading codebase | Read component source for actual selectors |
| Use generic selectors like `.btn-primary` | Use `getByRole`, `getByLabel` from actual UI |
| Fill in fake test data | Use data from test case Arrange section |
| Skip comments, write code directly | Comments first, code second — always |
| Generate TODO placeholders for unknown selectors | STOP and ask user or read codebase |
| Write assertion for behavior not in test case | Only assert what the test case specifies |

## Sources

- [Playwright Best Practices](https://playwright.dev/docs/best-practices)
- [Playwright Writing Tests](https://playwright.dev/docs/writing-tests)
- [BrowserStack Playwright Best Practices 2026](https://www.browserstack.com/guide/playwright-best-practices)
