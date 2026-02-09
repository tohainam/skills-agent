# E2E Automation Test Maintenance Guide

## Overview

This guide covers **Phase 6: MAINTAIN** of the `e2e-test-automation` skill — keeping automation tests in sync with test case documentation changes.

**Core principle:** Test case `.md` files are the source of truth. When they change, automation tests MUST be updated to match. The marker-based template enables safe re-generation without losing custom code.

## When to Run Maintenance

| Trigger | Action |
|---|---|
| `e2e-test-design` updates test cases | Run full maintenance scan |
| Manual edits to `.md` test case files | Run maintenance on affected module |
| User requests "update automation tests" | Run full or targeted maintenance |
| Periodic sync check | Run drift detection only (Step 6.1) |
| New test cases with `to_be_automated` | Generate new tests (Phase 3 flow from SKILL.md) |

## Maintenance Workflow

```
6.1: DETECT DRIFT ──→ 6.2: CLASSIFY ──→ 6.3: SMART MERGE ──→ 6.4: UPDATE LINKS ──→ 6.5: REPORT
      │                      │                    │                      │
      ▼                      ▼                    ▼                      ▼
 Hash comparison        What changed?       Re-generate +          Sync annotations
 Orphan detection       Impact level        preserve custom        & frontmatter
 New TC detection                           Update POM
```

---

## Step 6.1: DETECT DRIFT

**Goal:** Identify which automation tests are out of sync with their source test cases.

### Spec Body Hash Computation

For each test case `.md` file, compute a **spec body hash** — a hash of the markdown body (NOT the same as the `content_hash` field in YAML frontmatter, which tracks source code changes for the `e2e-test-design` skill).

```
spec_body_hash = SHA-256(markdown_body)[0:16]

Where markdown_body = everything AFTER the closing `---` of YAML frontmatter
```

This hash is stored in the `.spec.ts` header comment (`hash: xxxx`) and used to detect when the test case documentation has changed.

**Python equivalent:**

```python
import hashlib

def compute_spec_body_hash(md_file_path):
    with open(md_file_path, 'r') as f:
        content = f.read()
    # Extract body after YAML frontmatter
    parts = content.split('---', 2)
    if len(parts) >= 3:
        body = parts[2].strip()
    else:
        body = content.strip()
    return hashlib.sha256(body.encode()).hexdigest()[:16]
```

**Shell equivalent (for quick check):**

```bash
# Extract body after frontmatter and compute hash
awk '/^---$/{c++;next}c>=2' test-cases/campaign/TC-CAMP-001*.md | shasum -a 256 | cut -c1-16
```

> **Note:** The frontmatter `content_hash` field (managed by `e2e-test-design`) hashes source code files for code change detection. The `hash:` in `.spec.ts` headers (managed by this skill) hashes the `.md` body for documentation change detection. These are **different hashes** with different purposes.

### Scan Process

1. **Scan all `.spec.ts` files** in `{TEST_DIR}/` for `@testcase` annotations and hash values:

```
Parse from header comment:
// AUTO-GENERATED from TC-CAMP-001 | hash: a1b2c3d4e5f6g7h8
// Source: test-cases/campaign/TC-CAMP-001-create-new-campaign.md

Extract:
  - tc_id: TC-CAMP-001
  - stored_hash: a1b2c3d4e5f6g7h8
  - source_path: test-cases/campaign/TC-CAMP-001-create-new-campaign.md
```

2. **Scan all `.md` files** in `test-cases/` and compute current hash:

```
For each .md file:
  - Read id, automation_status from frontmatter
  - Compute current_hash from body
```

3. **Compare and classify:**

```
For each test spec:
  IF stored_hash != current_hash → CHANGED (needs update)
  IF source .md file not found  → ORPHAN (test has no matching TC)

For each test case .md:
  IF automation_status == "to_be_automated" AND no matching .spec.ts → NEW
  IF automation_status == "automated" AND no matching .spec.ts → BROKEN LINK
```

### Drift Report (internal, used by next steps)

```yaml
# Internal drift report
drift:
  changed:
    - tc_id: TC-CAMP-001
      spec_file: tests/e2e/campaign/TC-CAMP-001.spec.ts
      source_file: test-cases/campaign/TC-CAMP-001-create-new-campaign.md
      stored_hash: a1b2c3d4e5f6g7h8
      current_hash: x9y8z7w6v5u4t3s2
  orphans:
    - spec_file: tests/e2e/campaign/TC-CAMP-099.spec.ts
      reason: "Source .md not found"
  new:
    - tc_id: TC-CAMP-008
      source_file: test-cases/campaign/TC-CAMP-008-xxx.md
      automation_status: to_be_automated
  broken_links:
    - tc_id: TC-FILE-001
      source_file: test-cases/file-processing/TC-FILE-001-xxx.md
      expected_spec: tests/e2e/file-processing/TC-FILE-001.spec.ts
      reason: "automation_status is automated but spec file not found"
  up_to_date:
    - tc_id: TC-DEAL-001
      spec_file: tests/e2e/deal-mapping/TC-DEAL-001.spec.ts
```

---

## Step 6.2: CLASSIFY CHANGES

**Goal:** For each changed test case, determine what specifically changed and its impact level.

### Change Detection

Read the updated `.md` file and compare with what's currently in the `.spec.ts`:

| Section Changed | Impact | Action Needed |
|---|---|---|
| **Act (Test Steps)** changed | HIGH | Re-generate test body + may need new POM methods |
| **Arrange (Preconditions/Data)** changed | HIGH | Re-generate beforeEach + update test data |
| **Assert (Expected Results)** changed | MEDIUM | Re-generate assertion block |
| **Description** changed | LOW | No code change needed |
| **Frontmatter metadata** (priority, tags) | LOW | Update JSDoc annotation only |
| **Edge Cases** section changed | LOW | No code change (edge cases = separate TCs) |
| **Notes** section changed | NONE | No action needed |

### Practical Classification

Since we re-generate the entire auto-generated section anyway, the classification is mainly for **reporting** and **POM impact analysis**:

- **HIGH impact** (steps/data changed) → Check if POM needs new locators/methods
- **MEDIUM impact** (assertions changed) → Re-generate only, POM likely unchanged
- **LOW/NONE impact** (metadata/notes) → Update hash only, or just annotation

---

## Step 6.3: SMART DIFF + MERGE

**Goal:** Re-generate the auto-generated section while preserving any custom code the developer added.

### File Structure Recap

```typescript
// ═══════════════════════════════════════════════════════════════
// AUTO-GENERATED from TC-CAMP-001 | hash: {old_hash}
// ...
// ═══════════════════════════════════════════════════════════════

import { test, expect } from '../fixtures/base.fixture';

/** @testcase TC-CAMP-001 ... */
test.describe('TC-CAMP-001: ...', () => {
  // ... auto-generated test code ...
});

// ═══════════════════════════════════════════════════════════════
// END AUTO-GENERATED
// ═══════════════════════════════════════════════════════════════

// ── CUSTOM EXTENSIONS ──────────────────────────────────────────
// ... user's custom code preserved here ...
// ────────────────────────────────────────────────────────────────

// Custom helper function
async function setupExtraTestData() { ... }

// Additional test scenario
test('Custom edge case', async ({ page }) => { ... });
```

### Merge Algorithm

```
1. Read existing .spec.ts file
2. Split at "END AUTO-GENERATED" marker:
   - Part A = everything BEFORE and INCLUDING the marker line
   - Part B = everything AFTER the marker line (CUSTOM section)
3. Re-generate Part A from the updated .md test case:
   - Compute new spec body hash
   - Generate new test code following Phase 3 rules from SKILL.md
   - Include updated header with new hash
4. Concatenate: New Part A + Original Part B
5. Write the merged file
```

**Edge cases:**

| Case | Handling |
|---|---|
| No END AUTO-GENERATED marker found | File was manually created or marker was removed. Flag for manual review. Do NOT overwrite. |
| Custom section is empty | Safe to re-generate entire file |
| Custom section imports changed POM methods | Flag warning — custom code may break if POM methods were renamed |
| File has syntax errors | Flag for manual review. Attempt re-generation but warn user. |

### Edge Case Decision Tree

When multiple edge cases occur simultaneously, follow this priority order (check in sequence, stop at first match):

```
1. Test case .md ARCHIVED or DELETED
   → Mark .spec.ts as test.describe.skip() with warning comment
   → Flag for removal in report
   → Do NOT attempt smart merge

2. No END AUTO-GENERATED marker in .spec.ts
   → Flag for manual review, do NOT overwrite
   → Offer user 3 options: add markers / re-generate entirely / skip

3. Test case .md changed + custom code exists in .spec.ts
   → Smart merge: re-generate between markers, preserve custom section
   → Warn if custom code references POM methods that may have changed

4. Hash mismatch but generated code would be identical
   → Update hash in header comment only, no functional change

5. New test case with to_be_automated status
   → Generate new .spec.ts (full Phase 3 flow from SKILL.md)

6. Orphan .spec.ts (no matching .md found)
   → Add test.describe.skip() with warning comment
   → Flag in report for user decision
```

### POM Page Updates

When test case steps change, POM pages may need updates:

```
1. Parse all test cases in the module (not just the changed one)
2. Extract ALL unique UI elements and actions
3. Compare with existing POM page class
4. ADD new locators and methods (append to class)
5. KEEP existing locators and methods (even if not in test cases — may be used by custom code)
6. FLAG potentially unused locators in report (user decides to remove)
```

**NEVER remove existing POM locators or methods** — they might be used by custom test code. Only add new ones.

### Fixture Updates

If a new POM page class is created (new module), update `base.fixture.ts`:

```
1. Add import for new POM page
2. Add fixture type
3. Add fixture implementation
4. Keep all existing fixtures
```

---

## Step 6.4: UPDATE LINKS

**Goal:** Ensure all annotations and frontmatter references are accurate after re-generation.

### In .spec.ts files:

- Update `hash:` value in header comment to new spec body hash
- Update `@title` in JSDoc if title changed
- Update `@priority` if priority changed
- Verify `@testcase` ID matches (should not change)
- Verify `Source:` path is correct

### In .md test case files:

- Verify `automation_status: automated` is set
- Verify `automation_test_file` points to correct .spec.ts path
- If test file was moved/renamed, update the path

### Handle special cases:

- **Orphan tests** (no matching .md): Add `test.describe.skip()` and warning comment:

```typescript
// WARNING: Source test case not found. This test may be orphaned.
// Original source: test-cases/campaign/TC-CAMP-099-xxx.md
// Marked as skipped on: {date}
test.describe.skip('TC-CAMP-099: ...', () => { ... });
```

- **Broken links** (.md says automated but no .spec.ts): Clear `automation_test_file` from frontmatter and set `automation_status: to_be_automated` so it gets picked up in next generation run.

---

## Step 6.5: REPORT

**Goal:** Output a clear maintenance summary for the user.

### Report Format

```markdown
## Maintenance Report — {date}

### Summary
- Scanned: {N} test specs, {M} test cases
- Updated: {N} tests
- New: {N} tests generated
- Orphaned: {N} tests flagged
- Broken links: {N} fixed
- Up to date: {N} tests (no changes)

### Updated Tests

| TC ID | Change Impact | What Changed | Spec File |
|---|---|---|---|
| TC-CAMP-001 | HIGH | Steps 3-5 modified, new date picker interaction | campaign/TC-CAMP-001.spec.ts |
| TC-DEAL-004 | MEDIUM | 2 new assertions added | deal-mapping/TC-DEAL-004.spec.ts |
| TC-FILE-002 | LOW | Priority changed P2 → P1 | file-processing/TC-FILE-002.spec.ts |

### POM Updates

| Page | Changes |
|---|---|
| campaign.page.ts | +2 new locators, +1 new method |
| deal-mapping.page.ts | No changes |

### New Tests Generated

| TC ID | Title | Spec File |
|---|---|---|
| TC-CAMP-008 | Export campaign list | campaign/TC-CAMP-008.spec.ts |

### Orphaned Tests (needs review)

| Spec File | Reason |
|---|---|
| campaign/TC-CAMP-099.spec.ts | Source .md not found — marked as test.describe.skip() |

### Broken Links Fixed

| TC ID | Issue | Fix |
|---|---|---|
| TC-FILE-001 | automation_test_file pointed to deleted path | Reset to to_be_automated, re-generated |

### Warnings

- TC-CAMP-001: Custom section uses `campaignPage.oldMethod()` which no longer exists in POM. Manual fix needed.
- TC-DEAL-005: Test case has ambiguous step 4 — generated with TODO comment.
```

---

## Integration with e2e-test-design Maintenance

When the `e2e-test-design` skill runs its maintenance workflow (detect code/wiki changes → update .md files), the automation tests should be updated afterwards.

### Recommended flow:

```
1. Code or wiki changes detected
        ↓
2. e2e-test-design runs impact detection (3-level)
        ↓
3. e2e-test-design updates affected .md test cases
   (steps changed, data updated, new TCs created, old TCs archived)
        ↓
4. e2e-test-automation detects .md changes via spec body hash mismatch
        ↓
5. e2e-test-automation runs smart diff + merge on affected automation tests
        ↓
6. e2e-test-automation generates new tests for new TCs with to_be_automated
        ↓
7. e2e-test-automation outputs maintenance report
```

### Using e2e-test-design's impact report

If `e2e-test-design` generates an `impact-report.yaml`, you can use it to target maintenance:

```
Read impact-report.yaml:
  - HIGH impact TCs → definitely need automation test update
  - MEDIUM impact TCs → likely need update, verify
  - LOW impact TCs → probably just hash update
  - Archived TCs → mark automation tests as skipped
  - New TCs → generate if automation_status is to_be_automated
```

This avoids a full scan — you only process affected test cases.

---

## Troubleshooting

### "Marker not found" Error

If a `.spec.ts` file has no `END AUTO-GENERATED` marker:

1. **File was manually created** — It was never generated by this skill
2. **Marker was accidentally deleted** — User edited the file and removed it

**Resolution:** Flag to user. Do NOT overwrite. Offer to:
- a) Add markers to the existing file (manual placement by user)
- b) Re-generate the file entirely (user confirms loss of customizations)
- c) Skip this file in maintenance

### Hash Mismatch but No Meaningful Change

Sometimes test case formatting changes (extra whitespace, reordered notes) cause hash mismatch without any meaningful test impact.

**Detection:** Re-generate the auto-generated section and compare with existing. If the generated code is identical, just update the hash — no functional change.

### POM Method Renamed

If a POM method is renamed during maintenance (e.g., `clickCreate` → `clickCreateCampaign`):

1. Update all `.spec.ts` files that use the old method name
2. Check CUSTOM EXTENSIONS sections for old method usage
3. Flag in report if custom code uses the renamed method

### Circular Dependencies

If Module A's POM imports Module B's POM (e.g., navigating from campaign to deal-mapping):

- Keep cross-module navigation in the **test file**, not in POM
- POM should only know about its own module's page
- Use `page.goto()` for cross-module navigation in test files
