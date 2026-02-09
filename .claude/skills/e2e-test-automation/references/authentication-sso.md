# Authentication & SSO Handling in Playwright

## Overview

Playwright manages authentication via isolated `BrowserContext` with `storageState`. The recommended pattern: authenticate once in a setup project, save state to file, reuse across all tests.

**Security:** Auth state files contain sensitive cookies/tokens. ALWAYS add `playwright/.auth/` to `.gitignore`.

## Authentication Strategies

### Strategy 1: Shared Account (Most Common)

Authenticate once, share state across all test projects.

**Setup file** (`tests/auth.setup.ts`):

```typescript
import { test as setup, expect } from '@playwright/test';
import path from 'path';

const authFile = path.join(__dirname, '../playwright/.auth/user.json');

setup('authenticate', async ({ page }) => {
  await page.goto('/login');
  await page.getByLabel('Email').fill(process.env.TEST_USER_EMAIL!);
  await page.getByLabel('Password').fill(process.env.TEST_USER_PASSWORD!);
  await page.getByRole('button', { name: 'Sign in' }).click();

  // Wait for redirect after login
  await page.waitForURL('/dashboard');
  await expect(page.getByRole('heading', { name: 'Dashboard' })).toBeVisible();

  // Save auth state
  await page.context().storageState({ path: authFile });
});
```

**Config** (`playwright.config.ts`):

```typescript
export default defineConfig({
  projects: [
    { name: 'setup', testMatch: /.*\.setup\.ts/ },
    {
      name: 'chromium',
      use: {
        ...devices['Desktop Chrome'],
        storageState: 'playwright/.auth/user.json',
      },
      dependencies: ['setup'],
    },
  ],
});
```

### Strategy 2: API-Based Authentication (Faster)

Skip UI login entirely — authenticate via API:

```typescript
setup('authenticate', async ({ request }) => {
  await request.post('/api/auth/login', {
    data: {
      email: process.env.TEST_USER_EMAIL,
      password: process.env.TEST_USER_PASSWORD,
    },
  });
  await request.storageState({ path: authFile });
});
```

**When to use:** API login is faster and more stable. Prefer this when:
- Login API endpoint is available
- No CAPTCHA or MFA on API auth
- You don't need to test the login UI itself

### Strategy 3: Multiple Roles

Authenticate as different roles in separate setup steps:

```typescript
const STORAGE_STATE_ADMIN = 'playwright/.auth/admin.json';
const STORAGE_STATE_USER = 'playwright/.auth/user.json';

setup('authenticate as admin', async ({ page }) => {
  await page.goto('/login');
  await page.getByLabel('Email').fill(process.env.ADMIN_EMAIL!);
  await page.getByLabel('Password').fill(process.env.ADMIN_PASSWORD!);
  await page.getByRole('button', { name: 'Sign in' }).click();
  await page.waitForURL('/admin/dashboard');
  await page.context().storageState({ path: STORAGE_STATE_ADMIN });
});

setup('authenticate as user', async ({ page }) => {
  await page.goto('/login');
  await page.getByLabel('Email').fill(process.env.USER_EMAIL!);
  await page.getByLabel('Password').fill(process.env.USER_PASSWORD!);
  await page.getByRole('button', { name: 'Sign in' }).click();
  await page.waitForURL('/dashboard');
  await page.context().storageState({ path: STORAGE_STATE_USER });
});
```

**Use per test file:**

```typescript
// admin-tests.spec.ts
test.use({ storageState: STORAGE_STATE_ADMIN });

test('admin can manage users', async ({ page }) => { /* ... */ });
```

### Strategy 4: One Account Per Worker (Parallel Safety)

For tests that modify server-side state and can't share accounts:

```typescript
export const test = base.extend<{}, { workerStorageState: string }>({
  storageState: ({ workerStorageState }, use) => use(workerStorageState),

  workerStorageState: [async ({ browser }, use) => {
    const id = test.info().parallelIndex;
    const fileName = path.resolve(
      test.info().project.outputDir,
      `.auth/${id}.json`
    );

    if (fs.existsSync(fileName)) {
      await use(fileName);
      return;
    }

    const page = await browser.newPage({ storageState: undefined });
    const account = await acquireAccount(id); // pool of test accounts
    await page.goto('/login');
    await page.getByLabel('Email').fill(account.email);
    await page.getByLabel('Password').fill(account.password);
    await page.getByRole('button', { name: 'Sign in' }).click();
    await page.waitForURL('/dashboard');
    await page.context().storageState({ path: fileName });
    await page.close();
    await use(fileName);
  }, { scope: 'worker' }],
});
```

## SSO (Single Sign-On) Handling

SSO adds redirects to a third-party identity provider (Google, Okta, Azure AD, SAML). Playwright handles redirects automatically in most cases.

### SSO Login Flow

```typescript
setup('authenticate via SSO', async ({ page }) => {
  // 1. Navigate to app — triggers SSO redirect
  await page.goto('/');

  // 2. Wait for SSO provider login page
  await page.waitForURL(/accounts\.google\.com|login\.microsoftonline\.com|.*\.okta\.com/);

  // 3. Fill SSO credentials
  await page.getByLabel('Email').fill(process.env.SSO_EMAIL!);
  await page.getByRole('button', { name: 'Next' }).click();
  await page.getByLabel('Password').fill(process.env.SSO_PASSWORD!);
  await page.getByRole('button', { name: 'Sign in' }).click();

  // 4. Handle consent/MFA if needed
  // await page.getByRole('button', { name: 'Accept' }).click();

  // 5. Wait for redirect back to app
  await page.waitForURL('/dashboard');

  // 6. Save state
  await page.context().storageState({ path: authFile });
});
```

### SSO Best Practices

| Practice | Reason |
|---|---|
| Use API auth when possible | Avoids SSO redirect complexity |
| Use dedicated test accounts | Avoid MFA/CAPTCHA on test accounts |
| Request test tenant from IdP | Isolated SSO config for testing |
| Save & reuse storageState | Run SSO login once, reuse across tests |
| Set longer timeout for SSO setup | SSO involves multiple redirects: `setup.setTimeout(60000)` |

### TOTP/MFA Handling

If test accounts require MFA:

```typescript
import { authenticator } from 'otplib';

setup('authenticate with MFA', async ({ page }) => {
  await page.goto('/login');
  await page.getByLabel('Email').fill(process.env.SSO_EMAIL!);
  await page.getByLabel('Password').fill(process.env.SSO_PASSWORD!);
  await page.getByRole('button', { name: 'Sign in' }).click();

  // Generate TOTP code from shared secret
  const totpCode = authenticator.generate(process.env.TOTP_SECRET!);
  await page.getByLabel('Verification code').fill(totpCode);
  await page.getByRole('button', { name: 'Verify' }).click();

  await page.waitForURL('/dashboard');
  await page.context().storageState({ path: authFile });
});
```

## Session Storage Handling

Playwright `storageState` covers cookies and localStorage but NOT sessionStorage. If your app uses sessionStorage for auth tokens:

```typescript
// Save session storage after login
const sessionStorage = await page.evaluate(() => JSON.stringify(sessionStorage));
fs.writeFileSync('playwright/.auth/session.json', sessionStorage, 'utf-8');

// Restore in test setup
const sessionStorage = JSON.parse(
  fs.readFileSync('playwright/.auth/session.json', 'utf-8')
);
await context.addInitScript((storage) => {
  if (window.location.hostname === 'your-app.com') {
    for (const [key, value] of Object.entries(storage)) {
      window.sessionStorage.setItem(key, value as string);
    }
  }
}, sessionStorage);
```

## Unauthenticated Tests

For tests that verify unauthenticated behavior (login page, public pages):

```typescript
test.use({ storageState: { cookies: [], origins: [] } });

test('login page shows form', async ({ page }) => {
  await page.goto('/login');
  await expect(page.getByRole('heading', { name: 'Sign In' })).toBeVisible();
});
```

## Security Checklist

- [ ] Add `playwright/.auth/` to `.gitignore`
- [ ] Use environment variables for credentials (`process.env.*`)
- [ ] Never hardcode passwords in test files
- [ ] Use separate test accounts (not personal accounts)
- [ ] Clean up auth state files after CI runs
- [ ] Use HTTPS for all auth flows in CI

## Sources

- [Playwright Authentication Docs](https://playwright.dev/docs/auth)
- [Checkly Auth Guide](https://www.checklyhq.com/docs/learn/playwright/authentication/)
- [Filip Hric Auth Tutorial](https://filiphric.com/how-to-do-authentication-in-playwright)
