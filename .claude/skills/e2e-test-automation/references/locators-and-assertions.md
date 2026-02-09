# Playwright Locators & Assertions Reference

## Locator Priority (Highest to Lowest)

Always prefer user-facing locators. DOM-based selectors break when implementation changes.

| Priority | Locator | Use When |
|---|---|---|
| 1 | `page.getByRole()` | Buttons, headings, dialogs, checkboxes, tabs, links |
| 2 | `page.getByLabel()` | Form inputs with associated `<label>` |
| 3 | `page.getByPlaceholder()` | Inputs with placeholder text (no label) |
| 4 | `page.getByText()` | Static text content, messages, paragraphs |
| 5 | `page.getByTestId()` | Fallback — when no semantic locator works |

**NEVER use** unless absolutely necessary:
- `page.locator('.css-class')` — breaks on style changes
- `page.locator('#id')` — fragile, not user-facing
- XPath — verbose, brittle, hard to maintain

## Common Role-Based Locators

| UI Element | Locator |
|---|---|
| Button | `page.getByRole('button', { name: 'Submit' })` |
| Link | `page.getByRole('link', { name: 'Details' })` |
| Heading | `page.getByRole('heading', { name: 'Dashboard' })` |
| Dialog/Modal | `page.getByRole('dialog', { name: 'Confirm' })` |
| Checkbox | `page.getByRole('checkbox', { name: 'Accept terms' })` |
| Radio | `page.getByRole('radio', { name: 'Option A' })` |
| Tab | `page.getByRole('tab', { name: 'Settings' })` |
| Table header | `page.getByRole('columnheader', { name: 'Name' })` |
| Table row | `page.getByRole('row', { name: 'John Doe' })` |
| Table cell | `page.getByRole('cell', { name: 'Active' })` |
| Textbox | `page.getByRole('textbox', { name: 'Search' })` |
| Combobox | `page.getByRole('combobox', { name: 'Country' })` |
| Menu item | `page.getByRole('menuitem', { name: 'Delete' })` |
| Alert | `page.getByRole('alert')` |
| Navigation | `page.getByRole('navigation')` |
| List item | `page.getByRole('listitem')` |

## Locator Chaining & Filtering

### Chain locators to narrow scope

```typescript
// Find "Delete" button inside a specific row
page.getByRole('row', { name: 'John Doe' })
    .getByRole('button', { name: 'Delete' });
```

### Filter by text content

```typescript
// Find list item containing "Product 2"
page.getByRole('listitem').filter({ hasText: 'Product 2' });
```

### Filter by child locator

```typescript
// Find row that has a cell with "Active" status
page.getByRole('row').filter({
  has: page.getByRole('cell', { name: 'Active' })
});
```

### Nth element

```typescript
// First item in list
page.getByRole('listitem').first();
// Last item
page.getByRole('listitem').last();
// Specific index (0-based)
page.getByRole('listitem').nth(2);
```

## Locator Best Practices

### Exact vs Partial Matching

```typescript
// Exact match — won't match "Submit Form", only "Submit"
page.getByRole('button', { name: 'Submit', exact: true });

// Partial match (default) — matches "Submit", "Submit Form", etc.
page.getByRole('button', { name: 'Submit' });

// Regex matching
page.getByText(/welcome/i); // case-insensitive
```

### Reading Locators from Codebase

**CRITICAL:** Do NOT guess locator values. Read the actual source code to find:

| What to Check | Where to Look |
|---|---|
| Button text | Component JSX/template: `<button>Label</button>` or `<Button label="...">` |
| Input labels | `<label>` elements, `aria-label` attributes, `placeholder` |
| Dialog titles | Dialog/Modal component props: `title`, `aria-label` |
| ARIA roles | Custom `role` attributes, component library defaults |
| Test IDs | `data-testid` attributes in component source |

```bash
# Quick search for button labels in codebase
grep -r "getByRole\|aria-label\|data-testid\|<button\|<Button" src/components/
```

### When getByTestId is Acceptable

Use `getByTestId` only when:
1. Element has no visible text (icon-only buttons)
2. Multiple identical elements on page (no distinguishing text)
3. Dynamic content where text changes unpredictably
4. Complex composite components from UI libraries

**Always add a TODO comment when using getByTestId:**

```typescript
// TODO: Consider adding aria-label to this icon button for better accessibility
this.deleteIcon = page.getByTestId('delete-icon-btn');
```

## Web-First Assertions

### CORRECT — Auto-waits and retries

```typescript
await expect(page.getByText('Success')).toBeVisible();
await expect(page.getByRole('heading')).toHaveText('Dashboard');
await expect(page.getByRole('button')).toBeEnabled();
await expect(page).toHaveURL('/dashboard');
await expect(page).toHaveTitle('My App');
```

### WRONG — No auto-waiting, flaky

```typescript
// ❌ These evaluate once and don't retry
expect(await page.getByText('Success').isVisible()).toBe(true);
expect(await page.title()).toBe('My App');
const text = await page.getByRole('heading').textContent();
expect(text).toBe('Dashboard');
```

## Common Assertions Reference

| Assertion | Use When |
|---|---|
| `toBeVisible()` | Element exists and is visible |
| `toBeHidden()` | Element is hidden or not in DOM |
| `not.toBeVisible()` | Verify element disappears |
| `toHaveText('exact')` | Exact text match |
| `toContainText('partial')` | Text contains substring |
| `toHaveValue('value')` | Input has specific value |
| `toBeEnabled()` | Button/input is enabled |
| `toBeDisabled()` | Button/input is disabled |
| `toBeChecked()` | Checkbox/radio is checked |
| `toHaveCount(N)` | Number of matching elements |
| `toHaveAttribute('name', 'value')` | Element has specific attribute |
| `toHaveClass(/active/)` | Element has CSS class (regex) |
| `toHaveURL('/path')` | Page URL matches |
| `toHaveTitle('Title')` | Page title matches |

## Soft Assertions

Continue test execution after assertion failure — collect all failures at the end:

```typescript
await expect.soft(page.getByTestId('status')).toHaveText('Success');
await expect.soft(page.getByTestId('eta')).toHaveText('1 day');
// Test continues even if above assertions fail
```

**Use sparingly.** Best for checking multiple independent assertions in one test where you want to see all failures at once.

## Waiting Strategies

### CORRECT: Use web-first assertions for waiting

```typescript
// Wait for element to appear
await expect(page.getByText('Loaded')).toBeVisible();

// Wait for element to disappear
await expect(page.getByText('Loading...')).not.toBeVisible();

// Wait for URL change
await expect(page).toHaveURL('/dashboard');
```

### CORRECT: Use waitForResponse for API calls

```typescript
const responsePromise = page.waitForResponse('/api/campaigns');
await page.getByRole('button', { name: 'Load' }).click();
await responsePromise;
```

### WRONG: Never use arbitrary timeouts

```typescript
// ❌ NEVER do this — flaky and slow
await page.waitForTimeout(3000);
```

## Sources

- [Playwright Locators](https://playwright.dev/docs/locators)
- [Playwright Assertions](https://playwright.dev/docs/test-assertions)
- [Playwright Best Practices](https://playwright.dev/docs/best-practices)
