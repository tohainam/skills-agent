# Page Object Model & Fixtures — Advanced Patterns

## POM Architecture

One POM page class per module/feature. POM encapsulates locators and user interactions, keeping test specs clean and focused on test logic.

```
tests/e2e/
  pages/
    campaign.page.ts          ← One class per module
    deal-mapping.page.ts
  fixtures/
    base.fixture.ts           ← Single fixture file, all POM injections
```

## POM Page Class Structure

### Standard Pattern (< 50 locators)

Constructor-based `readonly` properties — simple, clear:

```typescript
import { type Locator, type Page } from '@playwright/test';

export class CampaignPage {
  readonly page: Page;

  // ── Locators ──────────────────────────────────────
  readonly createButton: Locator;
  readonly nameInput: Locator;
  readonly createDialog: Locator;
  readonly completeButton: Locator;
  readonly campaignList: Locator;

  constructor(page: Page) {
    this.page = page;
    this.createButton = page.getByRole('button', { name: 'Create campaign' });
    this.nameInput = page.getByLabel('Campaign name');
    this.createDialog = page.getByRole('dialog', { name: 'Create campaign' });
    this.completeButton = page.getByRole('button', { name: 'Complete' });
    this.campaignList = page.getByRole('table');
  }

  // ── Navigation ────────────────────────────────────
  async goto() {
    await this.page.goto('/campaigns');
  }

  // ── Actions ───────────────────────────────────────
  async fillName(name: string) {
    await this.nameInput.fill(name);
  }

  async selectBooking(bookingName: string) {
    await this.page.getByLabel('Related booking').fill(bookingName);
    await this.page.getByRole('option', { name: bookingName }).click();
  }
}
```

### Lazy Locator Pattern (50+ locators or dynamic content)

Getter-based — re-evaluated on each access, never stale:

```typescript
export class LargeFormPage {
  readonly page: Page;

  constructor(page: Page) {
    this.page = page;
  }

  // Lazy-loaded — computed on access
  get submitButton() {
    return this.page.getByRole('button', { name: 'Submit' });
  }

  get nameInput() {
    return this.page.getByLabel('Name');
  }

  // Dynamic locators based on parameters
  getTabByName(name: string) {
    return this.page.getByRole('tab', { name });
  }

  getRowByText(text: string) {
    return this.page.getByRole('row', { name: text });
  }
}
```

**When to use lazy pattern:**
- 50+ locators on the page
- Dynamic content that changes based on user actions
- Tabs/panels where locators are only valid in certain states

## POM Naming Conventions

| Element Type | Property Name Pattern | Method Name Pattern |
|---|---|---|
| Button | `{action}Button` (e.g., `createButton`) | `click{Action}()` (e.g., `clickCreate()`) |
| Input | `{field}Input` (e.g., `nameInput`) | `fill{Field}(value)` (e.g., `fillName('...')`) |
| Dialog | `{name}Dialog` | `open{Name}Dialog()`, `close{Name}Dialog()` |
| Dropdown | `{field}Dropdown` | `select{Field}(option)` |
| Table | `{name}Table` or `{name}List` | `getRow(text)`, `sortBy(column)` |
| Tab | `{name}Tab` | `switchTo{Name}Tab()` |
| Link | `{name}Link` | `clickLink{Name}()` |

## POM Rules

### DO
- Extract locators from **actual codebase** — read component source for labels, roles, test IDs
- Create one action method per user interaction described in test cases
- Keep action methods focused: one method = one user-visible action
- Use `readonly` for locators that don't change
- Return promises (async methods)

### DON'T
- Don't guess locator values — read the codebase
- Don't add locators not needed by any test case — no speculative additions
- Don't put assertions in POM — assertions belong in spec files
- Don't cross-reference other POM pages — each POM knows only its own page
- Don't exceed 500 lines — split into sub-pages if needed

## Splitting Large POM Pages

When a POM exceeds 500 lines:

```
pages/
  campaign/
    campaign-list.page.ts     ← List view locators + actions
    campaign-form.page.ts     ← Form/dialog locators + actions
    campaign-detail.page.ts   ← Detail view locators + actions
```

Update fixtures accordingly:

```typescript
type Fixtures = {
  campaignListPage: CampaignListPage;
  campaignFormPage: CampaignFormPage;
};
```

## Custom Fixtures

### Base Fixture Pattern

Single fixture file that extends `test` with all POM pages:

```typescript
// fixtures/base.fixture.ts
import { test as base } from '@playwright/test';
import { CampaignPage } from '../pages/campaign.page';
import { DealMappingPage } from '../pages/deal-mapping.page';

type Fixtures = {
  campaignPage: CampaignPage;
  dealMappingPage: DealMappingPage;
};

export const test = base.extend<Fixtures>({
  campaignPage: async ({ page }, use) => {
    await use(new CampaignPage(page));
  },
  dealMappingPage: async ({ page }, use) => {
    await use(new DealMappingPage(page));
  },
});

export { expect } from '@playwright/test';
```

### Fixture with Setup/Teardown

```typescript
export const test = base.extend<Fixtures>({
  campaignPage: async ({ page }, use) => {
    const campaignPage = new CampaignPage(page);
    // Setup: navigate to page
    await campaignPage.goto();
    // Provide to test
    await use(campaignPage);
    // Teardown: cleanup if needed
  },
});
```

### Worker-Scoped Fixtures

For expensive setup shared across tests in a worker (e.g., database seeding):

```typescript
type WorkerFixtures = {
  testData: TestDataSet;
};

export const test = base.extend<Fixtures, WorkerFixtures>({
  testData: [async ({}, use) => {
    const data = await seedTestDatabase();
    await use(data);
    await cleanupTestDatabase(data);
  }, { scope: 'worker' }],
});
```

### Automatic Fixtures

Run for every test without explicit declaration:

```typescript
export const test = base.extend<Fixtures>({
  // Automatically log failed test info
  autoLog: [async ({}, use, testInfo) => {
    await use();
    if (testInfo.status !== testInfo.expectedStatus) {
      console.log(`FAILED: ${testInfo.title}`);
    }
  }, { auto: true }],
});
```

### Fixture Timeout

For fixtures that need more time (e.g., database setup):

```typescript
heavyFixture: [async ({}, use) => {
  // Long-running setup
  await use(result);
}, { timeout: 60_000 }],
```

## Fixture Composition

Merge fixtures from multiple files:

```typescript
import { mergeTests } from '@playwright/test';
import { test as authTest } from './auth.fixture';
import { test as pomTest } from './pom.fixture';

export const test = mergeTests(authTest, pomTest);
export { expect } from '@playwright/test';
```

## Sources

- [Playwright POM](https://playwright.dev/docs/pom)
- [Playwright Fixtures](https://playwright.dev/docs/test-fixtures)
- [BrowserStack POM Guide](https://www.browserstack.com/guide/page-object-model-with-playwright)
