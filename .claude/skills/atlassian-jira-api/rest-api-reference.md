# Jira REST API Complete Reference

## Authentication

### Cloud — Basic Auth with API Token

**IMPORTANT: Always use explicit Authorization header.** Do NOT use `curl -u` or `curl --user` — Atlassian API tokens contain special characters (`=`, `+`, `/`) that break shell argument parsing and cause "blank argument" errors.

```bash
# Generate token at: https://id.atlassian.com/manage-profile/security/api-tokens
# Base64 encode: email:api_token
JIRA_AUTH=$(echo -n "user@example.com:API_TOKEN" | base64)
JIRA_URL="https://your-domain.atlassian.net"

curl -s -H "Authorization: Basic ${JIRA_AUTH}" \
  -H "Content-Type: application/json" \
  "${JIRA_URL}/rest/api/3/myself"
```

```bash
# WRONG — DO NOT USE (breaks with special chars in token):
# curl -u "user@example.com:API_TOKEN" ...
# curl --user "${EMAIL}:${TOKEN}" ...
```

### Cloud — OAuth 2.0 (3LO)

```bash
# Step 1: Redirect user to authorize
# https://auth.atlassian.com/authorize?
#   audience=api.atlassian.com
#   &client_id={client_id}
#   &scope=read:jira-work write:jira-work
#   &redirect_uri={callback_url}
#   &state={state}
#   &response_type=code
#   &prompt=consent

# Step 2: Exchange code for token
curl -X POST https://auth.atlassian.com/oauth/token \
  -H "Content-Type: application/json" \
  -d '{
    "grant_type": "authorization_code",
    "client_id": "{client_id}",
    "client_secret": "{client_secret}",
    "code": "{auth_code}",
    "redirect_uri": "{callback_url}"
  }'

# Step 3: Get cloud ID
curl -H "Authorization: Bearer ACCESS_TOKEN" \
  https://api.atlassian.com/oauth/token/accessible-resources

# Step 4: Make API calls
curl -H "Authorization: Bearer ACCESS_TOKEN" \
  https://api.atlassian.com/ex/jira/{cloudId}/rest/api/3/myself
```

**OAuth scopes:** `read:jira-work`, `write:jira-work`, `read:jira-user`, `manage:jira-project`, `manage:jira-configuration`

**Refresh tokens:** Rotate every use, expire after 90 days of inactivity.

### Data Center — Personal Access Token

```bash
# Generate in: Profile → Personal Access Tokens
curl -H "Authorization: Bearer YOUR_PAT" \
  -H "Content-Type: application/json" \
  https://jira.example.com/rest/api/2/myself
```

### Common Headers

```http
Content-Type: application/json
Accept: application/json
Authorization: Basic {base64} | Bearer {token}
X-Atlassian-Token: no-check    # Required for attachment uploads
```

## Issues

### Create Issue

```json
POST /rest/api/3/issue

// Cloud (v3 with ADF)
{
  "fields": {
    "project": { "key": "PROJ" },
    "issuetype": { "name": "Bug" },
    "summary": "Login page returns 500 error",
    "description": {
      "version": 1,
      "type": "doc",
      "content": [
        {
          "type": "paragraph",
          "content": [{ "type": "text", "text": "Steps to reproduce the issue." }]
        }
      ]
    },
    "assignee": { "accountId": "5b10ac8d82e05b22cc7d4ef5" },
    "reporter": { "accountId": "5b10ac8d82e05b22cc7d4ef5" },
    "priority": { "name": "High" },
    "labels": ["backend", "regression"],
    "components": [{ "name": "API" }],
    "fixVersions": [{ "name": "2.0" }],
    "environment": {
      "version": 1,
      "type": "doc",
      "content": [
        { "type": "paragraph", "content": [{ "type": "text", "text": "Production" }] }
      ]
    },
    "customfield_10001": "custom value"
  }
}

// Response: 201 Created
{
  "id": "10001",
  "key": "PROJ-123",
  "self": "https://your-domain.atlassian.net/rest/api/3/issue/10001"
}
```

```json
// DC/Server (v2 with wiki markup)
POST /rest/api/2/issue
{
  "fields": {
    "project": { "key": "PROJ" },
    "issuetype": { "name": "Bug" },
    "summary": "Login page returns 500 error",
    "description": "h3. Steps to reproduce\n# Go to /login\n# Enter valid credentials\n# Click Submit\n\n*Result:* 500 error\n*Expected:* Redirect to dashboard",
    "assignee": { "name": "john.doe" },
    "priority": { "name": "High" }
  }
}
```

### Get Issue

```
GET /rest/api/3/issue/{issueIdOrKey}
GET /rest/api/3/issue/PROJ-123?fields=summary,status,assignee
GET /rest/api/3/issue/PROJ-123?expand=changelog,transitions,renderedFields
```

**Useful expand values:** `changelog`, `transitions`, `renderedFields`, `names`, `schema`, `editmeta`

### Update Issue

```json
// SET fields directly
PUT /rest/api/3/issue/PROJ-123
{
  "fields": {
    "summary": "Updated summary",
    "priority": { "name": "Critical" }
  }
}

// Operations-based update (add/remove/set)
PUT /rest/api/3/issue/PROJ-123
{
  "update": {
    "labels": [
      { "add": "urgent" },
      { "remove": "low-priority" }
    ],
    "components": [
      { "set": [{ "name": "API" }, { "name": "Frontend" }] }
    ]
  }
}
```

**Update operations:** `set` (all fields), `add` (multi-value), `remove` (multi-value)

### Delete Issue

```
DELETE /rest/api/3/issue/PROJ-123
DELETE /rest/api/3/issue/PROJ-123?deleteSubtasks=true
```

### Transition Issue

```bash
# 1. Get available transitions
GET /rest/api/3/issue/PROJ-123/transitions

# Response:
{
  "transitions": [
    { "id": "11", "name": "To Do" },
    { "id": "21", "name": "In Progress" },
    { "id": "31", "name": "Done" }
  ]
}
```

```json
// 2. Execute transition
POST /rest/api/3/issue/PROJ-123/transitions
{
  "transition": { "id": "31" },
  "fields": {
    "resolution": { "name": "Done" }
  },
  "update": {
    "comment": [
      {
        "add": {
          "body": {
            "version": 1,
            "type": "doc",
            "content": [
              { "type": "paragraph", "content": [{ "type": "text", "text": "Fixed in commit abc123" }] }
            ]
          }
        }
      }
    ]
  }
}
```

### Issue Links

```json
POST /rest/api/3/issueLink
{
  "type": { "name": "Blocks" },
  "inwardIssue": { "key": "PROJ-123" },
  "outwardIssue": { "key": "PROJ-456" }
}
```

**Link types:** `Blocks`, `Cloners`, `Duplicate`, `Relates`

## Search

### JQL Search (POST — recommended)

```json
POST /rest/api/3/search/jql
{
  "jql": "project = PROJ AND status = 'In Progress' ORDER BY created DESC",
  "maxResults": 50,
  "fields": ["summary", "status", "assignee", "priority", "created"],
  "expand": ["changelog"]
}
```

**Response:**

```json
{
  "maxResults": 50,
  "total": 237,
  "startAt": 0,
  "isLast": false,
  "nextPageToken": "eyJhdCI6...",
  "issues": [
    {
      "id": "10001",
      "key": "PROJ-123",
      "self": "https://...",
      "fields": {
        "summary": "Issue title",
        "status": {
          "name": "In Progress",
          "statusCategory": { "name": "In Progress" }
        },
        "assignee": { "accountId": "5b10a...", "displayName": "John Doe" },
        "priority": { "name": "High" },
        "created": "2026-01-15T10:30:00.000+0000"
      }
    }
  ]
}
```

### Pagination (Cloud 2026)

```json
// Page 1
POST /rest/api/3/search/jql
{ "jql": "project = PROJ", "maxResults": 50 }

// Page 2 (use nextPageToken from response)
POST /rest/api/3/search/jql
{ "jql": "project = PROJ", "maxResults": 50, "nextPageToken": "eyJhdCI6..." }

// Continue until isLast: true
```

**IMPORTANT:** `startAt` is deprecated for Cloud search. Use `nextPageToken`.

### Pagination (DC/Server & Agile API)

```
GET /rest/api/2/search?jql=project=PROJ&startAt=0&maxResults=50
GET /rest/api/2/search?jql=project=PROJ&startAt=50&maxResults=50
```

## Comments

### Add Comment

```json
POST /rest/api/3/issue/PROJ-123/comment

// Cloud (ADF)
{
  "body": {
    "version": 1,
    "type": "doc",
    "content": [
      {
        "type": "paragraph",
        "content": [
          { "type": "text", "text": "This is " },
          { "type": "text", "text": "important", "marks": [{ "type": "strong" }] },
          { "type": "text", "text": " — please review." }
        ]
      }
    ]
  },
  "visibility": {
    "type": "role",
    "value": "Developers"
  }
}
```

```json
// DC/Server (wiki markup)
POST /rest/api/2/issue/PROJ-123/comment
{
  "body": "This is *important* — please review.",
  "visibility": {
    "type": "role",
    "value": "Developers"
  }
}
```

### Get Comments

```
GET /rest/api/3/issue/PROJ-123/comment
GET /rest/api/3/issue/PROJ-123/comment?orderBy=created&maxResults=10
```

### Update Comment

```json
PUT /rest/api/3/issue/PROJ-123/comment/{commentId}
{ "body": { ... } }
```

### Delete Comment

```
DELETE /rest/api/3/issue/PROJ-123/comment/{commentId}
```

## Attachments

### Add Attachment

```bash
JIRA_AUTH=$(echo -n "user@example.com:API_TOKEN" | base64)

curl -s -X POST \
  -H "Authorization: Basic ${JIRA_AUTH}" \
  -H "X-Atlassian-Token: no-check" \
  -F "file=@screenshot.png" \
  "https://your-domain.atlassian.net/rest/api/3/issue/PROJ-123/attachments"
```

**IMPORTANT:** Must include `X-Atlassian-Token: no-check` header. Content-Type is `multipart/form-data`. Do NOT use `curl -u` — API tokens contain special chars that break shell parsing.

### Get/Delete Attachment

```
GET /rest/api/3/attachment/{attachmentId}
GET /rest/api/3/attachment/content/{attachmentId}   # Download file
DELETE /rest/api/3/attachment/{attachmentId}
```

## Worklogs

### Add Worklog

```json
POST /rest/api/3/issue/PROJ-123/worklog
{
  "timeSpent": "3h 30m",
  "started": "2026-02-07T09:00:00.000+0000",
  "comment": {
    "version": 1,
    "type": "doc",
    "content": [
      { "type": "paragraph", "content": [{ "type": "text", "text": "Debugging login flow" }] }
    ]
  }
}
```

**Time formats:** `1w`, `2d`, `3h`, `30m` (or combined: `1w 2d 3h 30m`)

### Get/Update/Delete Worklog

```
GET /rest/api/3/issue/PROJ-123/worklog
PUT /rest/api/3/issue/PROJ-123/worklog/{worklogId}
DELETE /rest/api/3/issue/PROJ-123/worklog/{worklogId}
```

## Projects

### List Projects

```
GET /rest/api/3/project
GET /rest/api/3/project?expand=description,lead,issueTypes
GET /rest/api/3/project/search?query=test&maxResults=20
GET /rest/api/3/project/recent
```

### Get Project

```
GET /rest/api/3/project/{projectIdOrKey}
GET /rest/api/3/project/PROJ?expand=description,lead,issueTypes
```

### Create Project

```json
POST /rest/api/3/project
{
  "key": "PROJ",
  "name": "My Project",
  "projectTypeKey": "software",
  "projectTemplateKey": "com.pyxis.greenhopper.jira:gh-kanban",
  "lead": { "accountId": "5b10ac8d..." }
}
```

**Project types:** `software`, `service_desk`, `business`

### Get Project Statuses

```
GET /rest/api/3/project/PROJ/statuses
```

## Users

### Get Current User

```
GET /rest/api/3/myself
```

### Search Users

```
GET /rest/api/3/user/search?query=john&maxResults=50
GET /rest/api/3/user/search?query=john@example.com
```

**IMPORTANT (Cloud):** Users are identified by `accountId`, NOT username. The `username` and `userKey` fields have been removed from Cloud API.

### Get User

```
GET /rest/api/3/user?accountId=5b10ac8d82e05b22cc7d4ef5
```

## Agile API (Boards, Sprints, Epics)

### Boards

```
GET /rest/agile/1.0/board                          # List all boards
GET /rest/agile/1.0/board?type=scrum               # Filter by type
GET /rest/agile/1.0/board/{boardId}                # Get specific board
GET /rest/agile/1.0/board/{boardId}/issue           # Get board issues
GET /rest/agile/1.0/board/{boardId}/issue?jql=status!=Done
```

### Sprints

```
GET /rest/agile/1.0/board/{boardId}/sprint          # List sprints for board
GET /rest/agile/1.0/board/{boardId}/sprint?state=active,future
GET /rest/agile/1.0/sprint/{sprintId}               # Get sprint details
GET /rest/agile/1.0/sprint/{sprintId}/issue          # Get sprint issues
```

```json
// Create sprint
POST /rest/agile/1.0/sprint
{
  "name": "Sprint 24",
  "originBoardId": 5,
  "startDate": "2026-02-10T00:00:00.000Z",
  "endDate": "2026-02-24T00:00:00.000Z",
  "goal": "Complete authentication module"
}
```

```json
// Update sprint
PUT /rest/agile/1.0/sprint/{sprintId}
{
  "name": "Sprint 24 - Extended",
  "goal": "Updated goal"
}
```

```json
// Move issues to sprint (max 50 per request)
POST /rest/agile/1.0/sprint/{sprintId}/issue
{
  "issues": ["PROJ-1", "PROJ-2", "PROJ-3"]
}
```

```json
// Move issues to backlog
POST /rest/agile/1.0/backlog/issue
{
  "issues": ["PROJ-4", "PROJ-5"]
}
```

### Epics

```
GET /rest/agile/1.0/epic/{epicId}/issue              # Issues in epic
GET /rest/agile/1.0/epic/none/issue                   # Issues without epic
```

```json
// Move issues to epic
POST /rest/agile/1.0/epic/{epicId}/issue
{
  "issues": ["PROJ-1", "PROJ-2"]
}
```

## Filters

### Create Filter

```json
POST /rest/api/3/filter
{
  "name": "My Open Bugs",
  "jql": "project = PROJ AND issuetype = Bug AND resolution = Unresolved",
  "description": "All open bugs in PROJ",
  "sharePermissions": [
    { "type": "project", "project": { "key": "PROJ" } }
  ]
}
```

### Get/Update/Delete Filter

```
GET /rest/api/3/filter/{filterId}
GET /rest/api/3/filter/search?filterName=My&accountId={accountId}
PUT /rest/api/3/filter/{filterId}
DELETE /rest/api/3/filter/{filterId}
```

## Bulk Operations

### Bulk Create Issues

```json
POST /rest/api/3/issue/bulk
{
  "issueUpdates": [
    {
      "fields": {
        "project": { "key": "PROJ" },
        "issuetype": { "name": "Task" },
        "summary": "Task 1"
      }
    },
    {
      "fields": {
        "project": { "key": "PROJ" },
        "issuetype": { "name": "Task" },
        "summary": "Task 2"
      }
    }
  ]
}
```

### Bulk Transition Issues

```json
POST /rest/api/3/bulk/issues/transition
{
  "issues": [
    { "issueId": "10001", "transitionId": "31" },
    { "issueId": "10002", "transitionId": "31" }
  ]
}
// Returns: { "taskId": "xyz" } — poll for completion
```

### Bulk Move Issues

```json
POST /rest/api/3/bulk/issues/move
{
  "issues": ["PROJ-1", "PROJ-2"],
  "target": { "project": { "key": "DEST" } }
}
```

**Bulk limits:** Up to 1,000 issues per operation. Max 1,500,000 combined fields. Max 5 concurrent bulk requests per user.

### Check Bulk Operation Progress

```
GET /rest/api/3/bulk/{taskId}
```

## Webhooks

### Register Webhook

```json
POST /rest/api/3/webhook
{
  "url": "https://your-server.com/webhook",
  "webhooks": [
    {
      "events": ["jira:issue_created", "jira:issue_updated"],
      "jqlFilter": "project = PROJ"
    }
  ]
}
```

**Common events:** `jira:issue_created`, `jira:issue_updated`, `jira:issue_deleted`, `sprint_started`, `sprint_closed`, `board_configuration_changed`

**IMPORTANT:** Webhooks expire after 30 days. Call refresh endpoint to extend.

```
PUT /rest/api/3/webhook/refresh
DELETE /rest/api/3/webhook
```

## Fields

### Get All Fields

```
GET /rest/api/3/field
```

Returns both system and custom fields with `id`, `name`, `schema`.

### Get Create/Edit Metadata

```
GET /rest/api/3/issue/createmeta?projectKeys=PROJ&expand=projects.issuetypes.fields
GET /rest/api/3/issue/PROJ-123/editmeta
```

## Rate Limiting (Cloud — March 2, 2026)

### Points-Based Quota (Hourly)

| Tier       | Free      | Standard              | Premium               | Enterprise            |
| ---------- | --------- | --------------------- | --------------------- | --------------------- |
| Global     | 65,000/hr | N/A                   | N/A                   | N/A                   |
| Per-Tenant | 65,000/hr | 100,000 + (10\*users) | 130,000 + (20\*users) | 150,000 + (30\*users) |
| Max Cap    | —         | —                     | —                     | 500,000/hr            |

### Request Rate (Per-Second)

| Method     | Limit       |
| ---------- | ----------- |
| GET/POST   | 100 req/sec |
| PUT/DELETE | 50 req/sec  |

### Per-Issue Write Limits

- Short window: 20 writes per 2 seconds
- Long window: 100 writes per 30 seconds

### Response Headers

```http
RateLimit-Limit: 100
RateLimit-Remaining: 47
RateLimit-Reset: 1707300000
Retry-After: 30            # Only on 429 responses
```

### Backoff Strategy

```
1. Check Retry-After header on 429 response
2. If absent, use exponential backoff: 2s → 4s → 8s → 16s (max)
3. For quota limits (RateLimit-Reason: jira-quota-*): pause ALL requests
4. For burst limits (jira-burst-based): reduce rate to specific endpoint
5. For per-issue limits (jira-per-issue-on-write): delay same-issue writes
```

## Error Response Format

```json
// Single error
{
  "errorMessages": ["Issue Does Not Exist"],
  "errors": {}
}

// Field validation errors
{
  "errorMessages": [],
  "errors": {
    "summary": "You must specify a summary of the issue.",
    "issuetype": "valid issue type is required"
  }
}

// Permission error
{
  "errorMessages": ["You do not have permission to create issues in this project."],
  "errors": {}
}
```

## Practical Examples

### Script: Create Issue and Add Comment

```bash
JIRA_AUTH=$(echo -n "user@example.com:$API_TOKEN" | base64)
JIRA_URL="https://your-domain.atlassian.net"

# Create issue
RESPONSE=$(curl -s -X POST \
  -H "Authorization: Basic ${JIRA_AUTH}" \
  -H "Content-Type: application/json" \
  -d '{
    "fields": {
      "project": {"key": "PROJ"},
      "issuetype": {"name": "Task"},
      "summary": "Deploy v2.0 to staging"
    }
  }' \
  "${JIRA_URL}/rest/api/3/issue")

ISSUE_KEY=$(echo $RESPONSE | jq -r '.key')

# Add comment
curl -s -X POST \
  -H "Authorization: Basic ${JIRA_AUTH}" \
  -H "Content-Type: application/json" \
  -d '{
    "body": {
      "version": 1,
      "type": "doc",
      "content": [
        {"type": "paragraph", "content": [{"type": "text", "text": "Deployment initiated"}]}
      ]
    }
  }' \
  "${JIRA_URL}/rest/api/3/issue/$ISSUE_KEY/comment"
```

### Script: Search and Transition All Open Bugs

```bash
JIRA_AUTH=$(echo -n "user@example.com:$API_TOKEN" | base64)
JIRA_URL="https://your-domain.atlassian.net"

# Search for open bugs
ISSUES=$(curl -s -X POST \
  -H "Authorization: Basic ${JIRA_AUTH}" \
  -H "Content-Type: application/json" \
  -d '{
    "jql": "project = PROJ AND issuetype = Bug AND status = Open",
    "fields": ["key"]
  }' \
  "${JIRA_URL}/rest/api/3/search/jql" | jq -r '.issues[].key')

# Transition each to "In Progress" (transition ID 21)
for KEY in $ISSUES; do
  curl -s -X POST \
    -H "Authorization: Basic ${JIRA_AUTH}" \
    -H "Content-Type: application/json" \
    -d '{"transition": {"id": "21"}}' \
    "${JIRA_URL}/rest/api/3/issue/$KEY/transitions"
  echo "Transitioned $KEY"
done
```

### Script: Paginate Through All Issues

```bash
JIRA_AUTH=$(echo -n "user@example.com:$API_TOKEN" | base64)
JIRA_URL="https://your-domain.atlassian.net"
NEXT_TOKEN=""
PAGE=1

while true; do
  if [ -z "$NEXT_TOKEN" ]; then
    BODY='{"jql": "project = PROJ", "maxResults": 100, "fields": ["summary"]}'
  else
    BODY="{\"jql\": \"project = PROJ\", \"maxResults\": 100, \"nextPageToken\": \"$NEXT_TOKEN\", \"fields\": [\"summary\"]}"
  fi

  RESPONSE=$(curl -s -X POST \
    -H "Authorization: Basic ${JIRA_AUTH}" \
    -H "Content-Type: application/json" \
    -d "$BODY" \
    "${JIRA_URL}/rest/api/3/search/jql")

  echo "Page $PAGE: $(echo $RESPONSE | jq '.issues | length') issues"

  IS_LAST=$(echo $RESPONSE | jq -r '.isLast')
  if [ "$IS_LAST" = "true" ]; then break; fi

  NEXT_TOKEN=$(echo $RESPONSE | jq -r '.nextPageToken')
  PAGE=$((PAGE + 1))
done
```
