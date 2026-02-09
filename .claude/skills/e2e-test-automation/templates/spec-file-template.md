# Test Spec File Template

```typescript
// ═══════════════════════════════════════════════════════════════
// AUTO-GENERATED from {TC-ID} | hash: {content_hash_16chars}
// Source: test-cases/{module}/{TC-ID}-{slug}.md
// DO NOT EDIT between AUTO-GENERATED markers
// Re-run e2e-test-automation skill to update from test case changes
// ═══════════════════════════════════════════════════════════════

import { test, expect } from '../fixtures/base.fixture';

/**
 * @testcase {TC-ID}
 * @title {title from frontmatter}
 * @priority {priority}
 * @suite {suite}
 */
test.describe('{TC-ID}: {title}', () => {

  // ── ARRANGE ─────────────────────────────────────────────────
  test.beforeEach(async ({ {pomFixture} }) => {
    // Preconditions from test case Arrange section
    await {pomFixture}.goto();
    // Additional precondition setup...
  });

  // ── ACT + ASSERT ────────────────────────────────────────────
  test('{title}', async ({ {pomFixture}, page }) => {
    // Step 1: {step description from test case}
    await {pomFixture}.{action}({params});
    // Inline verify (if step has verify sub-item)
    await expect({locator}).toBeVisible();

    // Step 2: {step description}
    await {pomFixture}.{action}({params});

    // ... remaining steps mapped from Act section ...

    // ── ASSERT: Expected Results ──────────────────────────────
    // {assertion 1 description from test case}
    await expect({locator}).{assertion};
    // {assertion 2 description}
    await expect({locator}).{assertion};
    // ... remaining assertions from Assert section ...
  });
});

// ═══════════════════════════════════════════════════════════════
// END AUTO-GENERATED
// ═══════════════════════════════════════════════════════════════

// ── CUSTOM EXTENSIONS ──────────────────────────────────────────
// Add custom test helpers, additional assertions, or extended
// scenarios below this line. This section is PRESERVED during
// re-generation by the maintenance workflow.
// ────────────────────────────────────────────────────────────────
```

## Placeholders

| Placeholder | Replace with |
|---|---|
| `{TC-ID}` | Test case ID (e.g., `TC-CAMP-001`) |
| `{content_hash_16chars}` | First 16 chars of SHA-256 of .md body |
| `{module}` | Module folder name (e.g., `campaign`) |
| `{slug}` | Kebab-case title slug from .md filename |
| `{title}` | Title from test case frontmatter |
| `{priority}` | Priority from frontmatter (P0-P3) |
| `{suite}` | Suite from frontmatter |
| `{pomFixture}` | Fixture name (e.g., `campaignPage`) |
| `{action}` | POM method name (e.g., `clickCreateButton`) |
| `{params}` | Method parameters (e.g., `'Campaign Test 01/2026'`) |
| `{locator}` | Playwright locator expression |
| `{assertion}` | Assertion method (e.g., `toBeVisible()`) |

## Smart Merge Markers

- Everything between `AUTO-GENERATED` and `END AUTO-GENERATED` is **re-generated** during maintenance
- Everything after `CUSTOM EXTENSIONS` is **preserved** during re-generation
- The `hash:` value in the header detects when the source .md has changed
