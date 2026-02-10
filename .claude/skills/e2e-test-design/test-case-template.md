# E2E Test Case Template (AAA Pattern)

Use this template when generating E2E (End-to-End) test cases from codebase analysis.
All test cases follow the **AAA pattern**: Arrange (preconditions/setup), Act (user steps), Assert (expected results).

---

## Full Template

```markdown
---
# === REQUIRED FIELDS ===
id: TC-{MODULE}-{NNN} # Unique ID: TC-AUTH-001, TC-CHECKOUT-015
title: "{Brief descriptive title}" # Max 120 chars, describes user behavior
suite: "{module-name}" # Logical grouping: authentication, checkout, profile
priority: "{priority}" # P0 (critical) | P1 (high) | P2 (medium) | P3 (low)

# === RECOMMENDED FIELDS ===
test_type: "{test_type}" # happy_path | negative | edge_case | boundary | security | accessibility | destructive | state_transition | recovery | performance
tags: [smoke, regression, happy-path] # Filterable labels
preconditions: # State that MUST exist before test runs (Arrange)
  - "Condition 1"
  - "Condition 2"
source_files: # Source code files this test covers
  - "src/path/to/component.tsx"
  - "src/path/to/service.ts"
source_functions: # Function-level mapping for precise change detection
  - file: "src/path/to/component.tsx"
    function: "ComponentName"
    signature_hash: "a1b2c3d4" # 8-char hash, auto-generated during maintenance
  - file: "src/path/to/service.ts"
    function: "serviceFunction"
    signature_hash: "e5f6a7b8"
requirements: # Linked requirement/story IDs
  - "REQ-{MODULE}-001"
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
wiki_sources: # Confluence pages used as spec source
  - page_id: "{page-id}"
    title: "{Page Title}"
    space_key: "{SPACE}"
    version: {N}
    url: "https://domain.atlassian.net/wiki/spaces/{SPACE}/pages/{page-id}"
    sections: ["Section 1", "Section 2"]
wiki_images: # Images from Confluence pages
  - path: "_assets/{page-id}/{filename}"
    original_url: "https://domain.atlassian.net/wiki/..."
    description: "{What the image shows}"
---

## Description

[1-3 sentences explaining WHAT user flow this test validates and WHY it matters.
Focus on the end-to-end business scenario, not implementation details.]

## Arrange (Preconditions & Test Data)

**Preconditions:**
- [Precondition 1: initial system state]
- [Precondition 2: required data exists]
- [Precondition 3: user permissions/roles]

**Test Data:**

| Parameter | Value    | Notes           |
| --------- | -------- | --------------- |
| {param1}  | {value1} | {optional note} |
| {param2}  | {value2} |                 |

## Act (User Steps)

1. **[Action verb]** [specific user action with exact location/element]
   - Location: [page/URL/component]
   - Input: `{exact value or data}`
   - Interaction: [click/type/select/etc.]

2. **[Action verb]** [next specific user action]
   - Location: [specific element identifier]
   - Input: `{exact value}`

3. **[Action verb]** [continue step-by-step user flow]
   - Location: [where user interacts]

4. **[Action verb]** [final user action to trigger result]
   - Action: [what user does]

## Assert (Expected Results)

- [ ] [Specific, measurable outcome 1: what user sees/receives]
- [ ] [Specific, measurable outcome 2: system state change]
- [ ] [Specific, measurable outcome 3: data verification]
- [ ] [Specific, measurable outcome 4: UI feedback/confirmation]

## Edge Cases to Consider

- [Edge case 1: what happens when user...]
- [Edge case 2: boundary condition in user flow...]
- [Edge case 3: error scenario from user perspective...]

## Notes

[Any additional context, known issues, browser compatibility, or test environment requirements]
```

---

## Minimal Template (for quick generation)

```markdown
---
id: TC-{MODULE}-{NNN}
title: "{title}"
suite: "{suite}"
priority: "{priority}"
test_type: "{test_type}"
tags: [{tags}]
preconditions:
  - "{precondition}"
source_files:
  - "{file}"
source_functions:
  - file: "{file}"
    function: "{function}"
    signature_hash: "{hash}"
dependencies:
  - "{dependency}"
wiki_sources:
  - page_id: "{page-id}"
    title: "{title}"
content_hash: "{hash}"
impact_level: medium
---

## Description

{Brief description of the E2E user flow}

## Arrange (Preconditions & Test Data)

**Preconditions:**
- {precondition 1}
- {precondition 2}

**Test Data:**
{key test data for the scenario}

## Act (User Steps)

1. **{Action}** {specific user step with location and input}
2. **{Action}** {next user step}
3. **{Action}** {continue flow}

## Assert (Expected Results)

- [ ] {expected result 1}
- [ ] {expected result 2}
- [ ] {expected result 3}
```

---

## Example 1: Login E2E Flow

```markdown
---
id: TC-AUTH-001
title: User can log in with valid credentials and access dashboard
suite: authentication
priority: P0
tags: [smoke, critical-path, happy-path]
preconditions:
  - User account exists with email "testuser@example.com" and password "SecurePass123!"
  - Database is accessible
  - Application is running on http://localhost:3000
source_files:
  - src/pages/Login.tsx
  - src/components/LoginForm.tsx
  - src/services/authService.ts
  - src/pages/Dashboard.tsx
source_functions:
  - file: src/components/LoginForm.tsx
    function: handleSubmit
    signature_hash: "a1b2c3d4"
  - file: src/services/authService.ts
    function: login
    signature_hash: "e5f6a7b8"
  - file: src/services/authService.ts
    function: verifyCredentials
    signature_hash: "f9g0h1i2"
dependencies:
  - src/models/User.ts
  - src/utils/validation.ts
  - src/utils/tokenManager.ts
requirements:
  - REQ-AUTH-001
  - STORY-456
content_hash: "1a2b3c4d5e6f7a8b"
impact_level: high
automation_status: automated
estimated_time: "2 min"
---

## Description

Validates the complete login flow for a user with valid credentials. This test
ensures users can authenticate successfully and are redirected to the dashboard
with proper session establishment. This is a P0 critical user path.

## Arrange (Preconditions & Test Data)

**Preconditions:**
- User account exists in the database
- User email is verified
- No active session exists (user is logged out)
- Browser cookies are cleared

**Test Data:**

| Parameter | Value                    | Notes                  |
| --------- | ------------------------ | ---------------------- |
| Email     | testuser@example.com     | Valid registered email |
| Password  | SecurePass123!           | Correct password       |
| Dashboard | http://localhost:3000/dashboard | Expected redirect URL |

## Act (User Steps)

1. **Navigate** to the login page
   - Location: `http://localhost:3000/login`
   - Verify: Login form is visible with email and password fields

2. **Enter** email address in the email input field
   - Location: Email input field (id: "email" or name: "email")
   - Input: `testuser@example.com`
   - Interaction: Type the email address

3. **Enter** password in the password input field
   - Location: Password input field (id: "password" or name: "password")
   - Input: `SecurePass123!`
   - Interaction: Type the password (should be masked)

4. **Click** the "Login" button
   - Location: Submit button with text "Login" or "Sign In"
   - Action: Click to submit the login form

5. **Wait** for page transition
   - Expected: Loading indicator appears briefly
   - Expected: User is redirected to dashboard

## Assert (Expected Results)

- [ ] User is redirected to dashboard page (`/dashboard`)
- [ ] Dashboard displays user's name or email in header/navigation
- [ ] Session token is stored in browser (localStorage or cookies)
- [ ] No error messages are displayed
- [ ] User can see dashboard content (widgets, data, navigation menu)
- [ ] Logout button is visible in navigation
- [ ] Browser URL is `http://localhost:3000/dashboard`
- [ ] Page title updates to include "Dashboard"

## Edge Cases to Consider

- User enters wrong password: should display "Invalid credentials" error
- User enters non-existent email: should display "Invalid credentials" error
- User submits empty form: should display field validation errors
- Network timeout during login: should display connection error
- User session expires: should redirect back to login with appropriate message
- User tries to access dashboard while logged out: should redirect to login

## Notes

- Test should verify that password is never visible in network requests (check DevTools)
- Ensure CSRF token is properly included if applicable
- Test with different browsers: Chrome, Firefox, Safari
- Verify that "Remember Me" functionality works if implemented
```

---

## Example 2: Checkout E2E Flow

```markdown
---
id: TC-CHECKOUT-001
title: User can complete checkout with credit card and receive order confirmation
suite: checkout
priority: P0
tags: [smoke, critical-path, payment, happy-path]
preconditions:
  - User is logged in as "buyer@example.com"
  - Shopping cart contains 2 items: "Laptop ($999.99)" and "Mouse ($29.99)"
  - User has a saved shipping address or can enter a new one
  - Payment gateway (Stripe test mode) is available
  - Email service is configured
source_files:
  - src/pages/Checkout.tsx
  - src/components/CartSummary.tsx
  - src/components/ShippingForm.tsx
  - src/components/PaymentForm.tsx
  - src/services/paymentService.ts
  - src/services/orderService.ts
  - src/pages/OrderConfirmation.tsx
source_functions:
  - file: src/pages/Checkout.tsx
    function: CheckoutPage
    signature_hash: "c1d2e3f4"
  - file: src/components/PaymentForm.tsx
    function: handlePaymentSubmit
    signature_hash: "g5h6i7j8"
  - file: src/services/paymentService.ts
    function: processPayment
    signature_hash: "k9l0m1n2"
  - file: src/services/orderService.ts
    function: createOrder
    signature_hash: "o3p4q5r6"
dependencies:
  - src/models/Order.ts
  - src/models/Payment.ts
  - src/utils/stripe.ts
  - src/utils/emailService.ts
requirements:
  - REQ-CHECKOUT-001
  - REQ-PAYMENT-002
  - STORY-789
content_hash: "9f8e7d6c5b4a3c2d"
impact_level: high
automation_status: to_be_automated
estimated_time: "5 min"
---

## Description

Validates the complete checkout flow from cart review through payment processing
to order confirmation. This test ensures users can successfully purchase items,
make payment with credit card, and receive proper confirmation. This is a P0
critical business path representing the core revenue flow.

## Arrange (Preconditions & Test Data)

**Preconditions:**
- User is authenticated and logged in
- Shopping cart is not empty (contains test products)
- Product inventory is sufficient
- Stripe is in test mode
- Email delivery is working
- No pending orders for this user

**Test Data:**

| Parameter      | Value                    | Notes                        |
| -------------- | ------------------------ | ---------------------------- |
| Cart Total     | $1,029.98                | Laptop + Mouse               |
| Shipping Name  | Jane Smith               | Test user name               |
| Address        | 456 Oak Avenue           | Test address                 |
| City           | Los Angeles              | Valid city                   |
| State          | CA                       | Two-letter state code        |
| ZIP            | 90001                    | Valid ZIP                    |
| Card Number    | 4242 4242 4242 4242      | Stripe test card (success)   |
| Expiry         | 12/28                    | Future expiration            |
| CVC            | 123                      | Valid CVC                    |
| Email          | buyer@example.com        | User's email for confirmation|

## Act (User Steps)

1. **Navigate** to the checkout page
   - Location: `http://localhost:3000/checkout`
   - Verify: Page loads with cart summary section visible

2. **Review** cart summary
   - Location: Cart summary section (top or right side of checkout page)
   - Verify: See "Laptop - $999.99" listed
   - Verify: See "Mouse - $29.99" listed
   - Verify: Subtotal shows "$1,029.98"

3. **Enter** shipping address in the shipping form
   - Location: Shipping address section
   - Input Name field: `Jane Smith`
   - Input Address field: `456 Oak Avenue`
   - Input City field: `Los Angeles`
   - Select State dropdown: `CA`
   - Input ZIP field: `90001`

4. **Click** "Continue to Payment" button
   - Location: Bottom of shipping section
   - Action: Click to proceed to payment step
   - Verify: Payment form becomes visible

5. **Enter** credit card details in the payment form
   - Location: Payment section with card input fields
   - Input Card Number: `4242 4242 4242 4242` (type or paste)
   - Input Expiry Date: `12/28`
   - Input CVC: `123`
   - Input Cardholder Name: `Jane Smith`

6. **Review** order summary one final time
   - Location: Order summary panel (usually right sidebar)
   - Verify: Total amount shows "$1,029.98"
   - Verify: Shipping address is displayed correctly

7. **Click** "Place Order" button
   - Location: Bottom of payment section or order summary
   - Action: Click to submit order and process payment
   - Verify: Loading spinner or "Processing..." indicator appears

8. **Wait** for order processing and confirmation page
   - Expected: Page transitions to order confirmation
   - Expected: URL changes to `/order-confirmation` or `/order/{order-id}`

## Assert (Expected Results)

- [ ] Order confirmation page is displayed
- [ ] Order confirmation number is visible (format: `ORD-XXXXXX`)
- [ ] Success message displayed: "Your order has been placed successfully!"
- [ ] Order summary shows correct items: Laptop and Mouse
- [ ] Order total displays "$1,029.98"
- [ ] Shipping address is shown: "Jane Smith, 456 Oak Avenue, Los Angeles, CA 90001"
- [ ] Payment method shows last 4 digits: "•••• 4242"
- [ ] Estimated delivery date is displayed
- [ ] Order appears in user's order history (`/orders` or `/account/orders`)
- [ ] Email confirmation is sent to buyer@example.com
- [ ] Email contains order number, items, total, and shipping details
- [ ] Shopping cart is now empty
- [ ] Product inventory is decremented (Laptop: -1, Mouse: -1)
- [ ] Payment record exists in database with status "completed"
- [ ] Order record exists in database with status "pending" or "processing"

## Edge Cases to Consider

- Invalid credit card number: should display "Invalid card number" error
- Expired credit card: should display "Card expired" error
- Insufficient funds (use Stripe test card 4000000000009995): should show payment declined
- Network error during payment: should display error and not charge card
- Empty cart during checkout: should redirect to cart page with message
- Out of stock item: should display error before payment step
- Missing required shipping field: should show validation error
- Payment timeout: should handle gracefully and allow retry
- Duplicate order submission (double-click): should prevent duplicate charges

## Notes

- Use Stripe test cards: https://stripe.com/docs/testing
- Verify that card details are never logged in server logs
- Check that PCI compliance is maintained (card data handled by Stripe)
- Test should verify that payment is idempotent (no duplicate charges)
- Ensure 3D Secure flows work if enabled
- Test with different browsers: Chrome, Firefox, Safari, Edge
- Verify mobile responsiveness if applicable
- Check that order confirmation email is not in spam folder
```

---

## Example 3: Wiki-Sourced Test Case

```markdown
---
id: TC-ONBOARD-001
title: New employee can complete onboarding checklist and access all required systems
suite: onboarding
priority: P0
tags: [smoke, critical-path, happy-path, wiki-sourced]
preconditions:
  - HR has created employee record in HRIS system
  - IT has provisioned Active Directory account
  - Employee has received welcome email with login credentials
source_files:
  - src/pages/Onboarding.tsx
  - src/services/onboardingService.ts
  - src/components/OnboardingChecklist.tsx
source_functions:
  - file: src/services/onboardingService.ts
    function: completeOnboardingStep
    signature_hash: "d4e5f6a7"
  - file: src/services/onboardingService.ts
    function: getOnboardingProgress
    signature_hash: "b8c9d0e1"
wiki_sources:
  - page_id: "294913"
    title: "Employee Onboarding Process v3.2"
    space_key: "HR"
    version: 15
    url: "https://company.atlassian.net/wiki/spaces/HR/pages/294913"
    sections: ["Onboarding Steps", "System Access Requirements", "Compliance Checklist"]
  - page_id: "301547"
    title: "IT System Access Matrix"
    space_key: "IT"
    version: 8
    url: "https://company.atlassian.net/wiki/spaces/IT/pages/301547"
    sections: ["Standard Employee Access"]
wiki_images:
  - path: "_assets/294913/onboarding-flow-diagram.png"
    original_url: "https://company.atlassian.net/wiki/download/attachments/294913/onboarding-flow-diagram.png"
    description: "Onboarding workflow diagram showing 5 steps from HR setup to first-day completion"
  - path: "_assets/301547/access-matrix-table.png"
    original_url: "https://company.atlassian.net/wiki/download/attachments/301547/access-matrix-table.png"
    description: "System access matrix showing required permissions by role"
dependencies:
  - src/models/Employee.ts
  - src/utils/accessControl.ts
requirements:
  - REQ-HR-001
  - REQ-IT-003
content_hash: "7a8b9c0d1e2f3a4b"
impact_level: high
automation_status: to_be_automated
estimated_time: "8 min"
---

## Description

Validates the complete employee onboarding workflow as documented in the HR Confluence wiki
(page: "Employee Onboarding Process v3.2"). This test ensures new employees can complete
all onboarding steps, gain access to required systems per the IT System Access Matrix,
and satisfy compliance requirements. This is a P0 critical HR process.

**Wiki Spec Reference:** This test case is generated from Confluence pages 294913 and 301547.
Changes to those wiki pages should trigger a review of this test case.

## Arrange (Preconditions & Test Data)

**Preconditions:**
- Employee record exists in HRIS (Employee ID: EMP-2024-001)
- AD account provisioned with username "jsmith"
- Welcome email sent to john.smith@company.com
- Manager has approved onboarding in HR system

**Test Data:**

| Parameter      | Value                    | Notes                       |
| -------------- | ------------------------ | --------------------------- |
| Employee Name  | John Smith               | New hire, Engineering dept  |
| Employee ID    | EMP-2024-001             | Auto-generated by HRIS      |
| Username       | jsmith                   | AD username                 |
| Email          | john.smith@company.com   | Corporate email             |
| Department     | Engineering              | Determines access level     |
| Start Date     | 2026-02-15               | First day of employment     |
| Manager        | Jane Doe                 | Approving manager           |

**Wiki-Sourced Requirements:**
- Per "Employee Onboarding Process v3.2" (page 294913): 5 onboarding steps must be completed
- Per "IT System Access Matrix" (page 301547): Engineering role requires access to GitHub, Jira, Confluence, Slack, and AWS Console

## Act (Test Steps)

1. **Navigate** to the onboarding portal
   - Location: `https://company.com/onboarding`
   - Verify: Welcome page displays employee name and onboarding checklist

2. **Review** onboarding checklist
   - Location: Onboarding checklist panel
   - Verify: 5 steps listed per wiki spec: Personal Info, Tax Forms, Benefits, System Access, Compliance Training

3. **Complete** Step 1: Personal Information
   - Action: Fill in personal details form (emergency contact, address)
   - Verify: Step 1 marked as complete with green checkmark

4. **Complete** Step 2: Tax Forms
   - Action: Upload signed W-4 and state tax forms
   - Verify: Documents uploaded successfully, Step 2 marked complete

5. **Complete** Step 3: Benefits Enrollment
   - Action: Select health plan, dental plan, and 401k contribution
   - Verify: Benefits selections saved, Step 3 marked complete

6. **Complete** Step 4: System Access Verification
   - Action: Click "Verify Access" for each system (GitHub, Jira, Confluence, Slack, AWS)
   - Verify: Each system shows "Access Confirmed" status

7. **Complete** Step 5: Compliance Training
   - Action: Complete security awareness training module
   - Verify: Training completion certificate generated, Step 5 marked complete

8. **Submit** completed onboarding checklist
   - Action: Click "Complete Onboarding" button
   - Verify: Confirmation page displays "Onboarding Complete"

## Assert (Expected Results)

**Immediate Feedback:**
- [ ] All 5 onboarding steps show green checkmark (complete)
- [ ] Progress bar shows 100%
- [ ] "Onboarding Complete" confirmation message displays

**System Access (per IT System Access Matrix, page 301547):**
- [ ] GitHub: repository access granted for Engineering team
- [ ] Jira: project access for Engineering board
- [ ] Confluence: space access for Engineering and General spaces
- [ ] Slack: added to #engineering and #general channels
- [ ] AWS Console: read-only access to staging environment

**System State:**
- [ ] Employee record updated with status "Active" in HRIS
- [ ] Onboarding completion date recorded
- [ ] Manager receives notification email
- [ ] HR receives completion report
- [ ] Compliance training certificate stored in employee file
- [ ] All uploaded documents stored securely

## Edge Cases to Consider

- Employee tries to skip a required step: should display "Complete previous steps first" message
- System access verification fails for one system: should show retry option and IT support contact
- Employee uploads invalid document format: should display format requirements
- Network timeout during document upload: should allow resume/retry
- Manager has not approved onboarding: should show "Pending Approval" status

## Notes

- Test data must be coordinated with HR and IT test environments
- System access verification depends on AD sync (may have 15-min delay)
- Compliance training module requires separate test environment setup
- This test case should be reviewed when wiki pages 294913 or 301547 are updated
```
