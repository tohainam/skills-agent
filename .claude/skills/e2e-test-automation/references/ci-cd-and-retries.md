# CI/CD Setup & Flaky Test Handling

## GitHub Actions Setup

### Basic Workflow

```yaml
# .github/workflows/playwright.yml
name: Playwright Tests
on:
  push:
    branches: [main, master]
  pull_request:
    branches: [main, master]

jobs:
  test:
    timeout-minutes: 60
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-node@v4
        with:
          node-version: lts/*
      - name: Install dependencies
        run: npm ci
      - name: Install Playwright Browsers
        run: npx playwright install --with-deps
      - name: Run Playwright tests
        run: npx playwright test
      - uses: actions/upload-artifact@v4
        if: ${{ !cancelled() }}
        with:
          name: playwright-report
          path: playwright-report/
          retention-days: 30
```

### Sharded Execution (Large Test Suites)

```yaml
jobs:
  test:
    timeout-minutes: 60
    runs-on: ubuntu-latest
    strategy:
      fail-fast: false
      matrix:
        shardIndex: [1, 2, 3, 4]
        shardTotal: [4]
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-node@v4
        with:
          node-version: lts/*
      - run: npm ci
      - run: npx playwright install --with-deps
      - name: Run Playwright tests
        run: npx playwright test --shard=${{ matrix.shardIndex }}/${{ matrix.shardTotal }}
      - uses: actions/upload-artifact@v4
        if: ${{ !cancelled() }}
        with:
          name: blob-report-${{ matrix.shardIndex }}
          path: blob-report
          retention-days: 1
```

### Docker-Based Execution

```yaml
jobs:
  test:
    timeout-minutes: 60
    runs-on: ubuntu-latest
    container:
      image: mcr.microsoft.com/playwright:v1.58.0-noble
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-node@v4
        with:
          node-version: lts/*
      - run: npm ci
      - run: npx playwright test
        env:
          HOME: /root
```

## Playwright Config for CI

```typescript
import { defineConfig, devices } from '@playwright/test';

export default defineConfig({
  testDir: './tests/e2e',
  fullyParallel: true,
  forbidOnly: !!process.env.CI,       // Fail if test.only in CI
  retries: process.env.CI ? 2 : 0,    // Retry in CI only
  workers: process.env.CI ? 1 : undefined, // Sequential in CI for stability
  reporter: process.env.CI ? 'blob' : 'html',
  use: {
    baseURL: process.env.BASE_URL || 'http://localhost:3000',
    trace: 'on-first-retry',          // Trace on first retry
    screenshot: 'only-on-failure',
    video: 'retain-on-failure',
  },
  projects: [
    { name: 'setup', testMatch: /.*\.setup\.ts/ },
    {
      name: 'chromium',
      use: { ...devices['Desktop Chrome'], storageState: 'playwright/.auth/user.json' },
      dependencies: ['setup'],
    },
    {
      name: 'firefox',
      use: { ...devices['Desktop Firefox'], storageState: 'playwright/.auth/user.json' },
      dependencies: ['setup'],
    },
    {
      name: 'webkit',
      use: { ...devices['Desktop Safari'], storageState: 'playwright/.auth/user.json' },
      dependencies: ['setup'],
    },
  ],
});
```

## Test Retry Configuration

### Global Retries

```typescript
// playwright.config.ts
export default defineConfig({
  retries: 2, // Retry failed tests up to 2 times
});
```

### Per-Describe Retries

```typescript
test.describe('flaky module', () => {
  test.describe.configure({ retries: 3 });

  test('test that sometimes fails', async ({ page }) => {
    // ...
  });
});
```

### CLI Override

```bash
npx playwright test --retries=3
```

## Test Result Categories

| Category | Meaning |
|---|---|
| **passed** | Test passed on first run |
| **flaky** | Test failed initially but passed on retry |
| **failed** | Test failed on all attempts (including retries) |
| **skipped** | Test was skipped (`test.skip()`) |

**Flaky status is a signal** — the test is unreliable and needs investigation, even though it passed.

## Retry-Aware Test Code

```typescript
test('cleanup on retry', async ({ page }, testInfo) => {
  if (testInfo.retry) {
    // Clean up stale data from previous attempt
    await cleanSomeCachesOnTheServer();
  }
  // ... test code
});
```

## Serial Mode with Retries

```typescript
test.describe.serial('dependent tests', () => {
  test('step 1: create', async ({ page }) => { /* ... */ });
  test('step 2: verify', async ({ page }) => { /* ... */ });
  test('step 3: cleanup', async ({ page }) => { /* ... */ });
});
```

When a test in serial group fails:
1. Subsequent tests in the group are **skipped**
2. The **entire group** retries from the beginning

## Flaky Test Prevention

### Root Causes & Fixes

| Cause | Fix |
|---|---|
| Timing issues | Use web-first assertions: `await expect(locator).toBeVisible()` |
| Animation delays | Wait for final state, not intermediate |
| Network races | Use `waitForResponse()` or mock network |
| Shared state between tests | Ensure test isolation via fixtures |
| Element not actionable | Playwright auto-waits, but check overlapping elements |
| Stale locators | Use role/label locators, not CSS |

### Anti-Patterns

```typescript
// ❌ WRONG — arbitrary timeout
await page.waitForTimeout(3000);

// ✅ CORRECT — wait for specific condition
await expect(page.getByText('Loaded')).toBeVisible();

// ❌ WRONG — checking stale state
const isVisible = await page.getByText('Success').isVisible();
expect(isVisible).toBe(true);

// ✅ CORRECT — auto-retrying assertion
await expect(page.getByText('Success')).toBeVisible();
```

## Debugging in CI

### Trace Viewer

Traces are captured on first retry (with `trace: 'on-first-retry'`):

```bash
# Download artifact from CI
# Open trace locally
npx playwright show-trace trace.zip
```

### Useful Reporter Options

```typescript
reporter: [
  ['html', { open: 'never' }],     // HTML report (don't auto-open in CI)
  ['junit', { outputFile: 'results.xml' }], // JUnit for CI integration
],
```

## .gitignore for Playwright

```gitignore
# Playwright
/test-results/
/playwright-report/
/blob-report/
/playwright/.cache/
/playwright/.auth/
```

## Sources

- [Playwright CI](https://playwright.dev/docs/ci)
- [Playwright CI Intro](https://playwright.dev/docs/ci-intro)
- [Playwright Retries](https://playwright.dev/docs/test-retries)
- [BrowserStack Flaky Tests Guide](https://www.browserstack.com/guide/playwright-flaky-tests)
