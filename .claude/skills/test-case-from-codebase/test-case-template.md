# Test Case Template

Use this template when generating test cases from codebase analysis.
Copy and fill in all required fields. Remove optional fields if not needed.

---

## Full Template

```markdown
---
# === REQUIRED FIELDS ===
id: TC-{MODULE}-{NNN} # Unique ID: TC-AUTH-001, TC-PAY-015
title: "{Brief descriptive title}" # Max 120 chars, describes behavior
suite: "{module-name}" # Logical grouping: authentication, payments, users
type: "{test-type}" # unit | integration | e2e | api | ui | performance | security
priority: "{priority}" # P0 (critical) | P1 (high) | P2 (medium) | P3 (low)

# === RECOMMENDED FIELDS ===
tags: [smoke, regression, happy-path] # Filterable labels
preconditions: # State that MUST exist before test runs
  - "Condition 1"
  - "Condition 2"
source_files: # Source code files this test covers
  - "src/path/to/file.ts"
  - "src/path/to/related-file.ts"
source_functions: # Function-level mapping for precise change detection
  - file: "src/path/to/file.ts"
    function: "functionName"
    signature_hash: "a1b2c3d4" # 8-char hash, auto-generated during maintenance
  - file: "src/path/to/related-file.ts"
    function: "relatedFunction"
    signature_hash: "e5f6a7b8"
requirements: # Linked requirement/story IDs
  - "REQ-AUTH-001"
  - "STORY-1234"

# === OPTIONAL FIELDS ===
severity: "{severity}" # critical | major | moderate | minor | cosmetic
automation_status: manual # manual | automated | to_be_automated
postconditions: # State/cleanup after test
  - "Condition to verify after test"
content_hash: "1a2b3c4d5e6f7a8b" # 16-char hash of source content at last review
impact_level: medium # none | low | medium | high — assessed at last maintenance
dependencies: # Files imported by source_files (for transitive detection)
  - "src/path/to/dependency.ts"
version: "1.0" # Test case version
author: "{name}" # Who wrote this test case
created_date: "YYYY-MM-DD"
modified_date: "YYYY-MM-DD"
estimated_time: "5 min" # Estimated execution time
---

## Description

[1-3 sentences explaining WHAT this test validates and WHY it matters.
Focus on the business behavior, not implementation details.]

## Steps

1. **[Action verb]** [specific instruction with exact data]
   - Input: `{exact value or data}`
   - Target: [element/endpoint/component]

2. **[Action verb]** [next specific instruction]
   - Input: `{exact value}`

3. **[Verify]** [what to check]
   - Check: [specific assertion]

## Expected Results

- [ ] [Specific, measurable outcome 1]
- [ ] [Specific, measurable outcome 2]
- [ ] [Specific, measurable outcome 3]

## Test Data

| Parameter | Value    | Notes           |
| --------- | -------- | --------------- |
| {param1}  | {value1} | {optional note} |
| {param2}  | {value2} |                 |

## Edge Cases to Consider

- [Edge case 1 — what happens when...]
- [Edge case 2 — boundary condition...]
- [Edge case 3 — error scenario...]

## Notes

[Any additional context, known issues, or dependencies]
```

---

## Minimal Template (for quick generation)

```markdown
---
id: TC-{MODULE}-{NNN}
title: "{title}"
suite: "{suite}"
type: "{type}"
priority: "{priority}"
tags: [{ tags }]
preconditions:
  - "{precondition}"
source_files:
  - "{file}"
# Optional: add source_functions, content_hash, dependencies for enhanced change detection
# See full template above for details
---

## Description

{description}

## Steps

1. {step 1}
2. {step 2}
3. {step 3}

## Expected Results

- [ ] {result 1}
- [ ] {result 2}
```

---

## Examples by Test Type

### API Test Case

````markdown
---
id: TC-API-001
title: Create user with valid data returns 201
suite: users
type: api
priority: P1
tags: [smoke, regression, happy-path]
preconditions:
  - API server is running
  - Database is accessible
  - No user with email "test@example.com" exists
source_files:
  - src/routes/users.ts
  - src/services/userService.ts
  - src/models/User.ts
source_functions:
  - file: src/routes/users.ts
    function: createUserHandler
    signature_hash: "f1e2d3c4"
  - file: src/services/userService.ts
    function: createUser
    signature_hash: "b5a6c7d8"
dependencies:
  - src/models/User.ts
  - src/utils/validation.ts
---

## Description

Validates that the user creation endpoint accepts valid user data
and returns a 201 Created response with the user object.

## Steps

1. **Send** POST request to `/api/v1/users`
   - Headers: `Content-Type: application/json`
   - Body:
     ```json
     {
       "name": "John Doe",
       "email": "test@example.com",
       "password": "SecurePass123!"
     }
     ```

2. **Verify** response status code
   - Expected: `201 Created`

3. **Verify** response body structure
   - Check: body contains `id`, `name`, `email`, `createdAt`
   - Check: body does NOT contain `password`

4. **Verify** database state
   - Check: user record exists with email "test@example.com"
   - Check: password is hashed (not plaintext)

## Expected Results

- [ ] Response status is `201 Created`
- [ ] Response body contains user `id` (non-empty string/number)
- [ ] Response body `name` equals "John Doe"
- [ ] Response body `email` equals "test@example.com"
- [ ] Response body does NOT include `password` field
- [ ] User record exists in database
- [ ] Stored password is bcrypt-hashed

## Test Data

| Parameter | Value            | Notes                 |
| --------- | ---------------- | --------------------- |
| name      | John Doe         | Valid full name       |
| email     | test@example.com | Unique email          |
| password  | SecurePass123!   | Meets password policy |
````

### UI/E2E Test Case

```markdown
---
id: TC-UI-001
title: User can complete checkout with credit card
suite: checkout
type: e2e
priority: P0
tags: [smoke, critical-path]
preconditions:
  - User is logged in as "buyer@example.com"
  - Shopping cart contains at least 1 item
  - Test credit card is available (4242424242424242)
source_files:
  - src/pages/Checkout.tsx
  - src/components/PaymentForm.tsx
  - src/services/paymentService.ts
---

## Description

Validates the complete checkout flow from cart review through
payment confirmation. This is a P0 critical business path.

## Steps

1. **Navigate** to `/checkout`
   - Verify: Cart summary displays items and total

2. **Enter** shipping address
   - Name: "John Doe"
   - Address: "123 Main St"
   - City: "San Francisco"
   - State: "CA"
   - Zip: "94105"

3. **Click** "Continue to Payment"
   - Verify: Payment form is displayed

4. **Enter** credit card details
   - Number: `4242 4242 4242 4242`
   - Expiry: `12/28`
   - CVC: `123`

5. **Click** "Place Order"
   - Verify: Loading spinner appears

6. **Wait** for confirmation page
   - Verify: Order confirmation number is displayed
   - Verify: Email confirmation is sent

## Expected Results

- [ ] Cart summary shows correct items and total
- [ ] Shipping form validates all required fields
- [ ] Payment processes successfully
- [ ] Order confirmation page displays with order number
- [ ] Confirmation email is received
- [ ] Order appears in user's order history
- [ ] Inventory is decremented
```

### Security Test Case

```markdown
---
id: TC-SEC-001
title: SQL injection in login form is prevented
suite: authentication
type: security
priority: P0
tags: [security, owasp, injection]
preconditions:
  - Login page is accessible
  - WAF/input sanitization is active
source_files:
  - src/auth/login.ts
  - src/middleware/sanitize.ts
---

## Description

Validates that the login endpoint properly sanitizes input
to prevent SQL injection attacks (OWASP A03:2021).

## Steps

1. **Send** POST to `/api/auth/login`
   - Body: `{"email": "' OR '1'='1", "password": "anything"}`
   - Expected: Authentication fails

2. **Send** POST to `/api/auth/login`
   - Body: `{"email": "admin'--", "password": ""}`
   - Expected: Authentication fails

3. **Send** POST to `/api/auth/login`
   - Body: `{"email": "'; DROP TABLE users;--", "password": ""}`
   - Expected: Authentication fails, no data loss

4. **Verify** database integrity
   - Check: users table exists and data is intact

## Expected Results

- [ ] All injection attempts return 400 or 401 (not 500)
- [ ] No SQL errors exposed in response body
- [ ] Database tables are unaffected
- [ ] Attempts are logged in security audit log
- [ ] No sensitive data leaked in error messages
```

### Unit Test Case

```markdown
---
id: TC-CALC-001
title: Calculate discount applies 10% for orders over $100
suite: pricing
type: unit
priority: P1
tags: [business-logic, calculation]
preconditions:
  - calculateDiscount function is available
source_files:
  - src/services/pricing.ts
---

## Description

Validates the discount calculation business rule: orders over $100
receive a 10% discount on the subtotal.

## Steps

1. **Call** `calculateDiscount(subtotal: 150.00)`
   - Expected return: `15.00`

2. **Call** `calculateDiscount(subtotal: 100.01)`
   - Expected return: `10.001` (rounded to `10.00`)

3. **Call** `calculateDiscount(subtotal: 100.00)`
   - Expected return: `0.00` (exactly $100 does NOT qualify)

4. **Call** `calculateDiscount(subtotal: 99.99)`
   - Expected return: `0.00`

5. **Call** `calculateDiscount(subtotal: 0)`
   - Expected return: `0.00`

6. **Call** `calculateDiscount(subtotal: -10)`
   - Expected: throws error or returns `0.00`

## Expected Results

- [ ] $150 order gets $15 discount
- [ ] $100.01 order gets $10.00 discount (rounded)
- [ ] Exactly $100 gets no discount (boundary)
- [ ] Below $100 gets no discount
- [ ] Zero amount returns zero discount
- [ ] Negative amount is handled gracefully

## Test Data

| Subtotal | Expected Discount | Category              |
| -------- | ----------------- | --------------------- |
| 150.00   | 15.00             | Happy path            |
| 100.01   | 10.00             | Boundary (just above) |
| 100.00   | 0.00              | Boundary (exact)      |
| 99.99    | 0.00              | Boundary (just below) |
| 0.00     | 0.00              | Edge case             |
| -10.00   | Error/0.00        | Invalid input         |
```
