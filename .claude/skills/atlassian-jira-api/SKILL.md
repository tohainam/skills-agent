---
name: atlassian-jira-api
description: "Use before making any HTTP request to Jira REST API (v2 or v3). Use when creating, reading, updating, or deleting issues, comments, attachments, worklogs, projects, users, components, versions, or custom fields via API. Use when building curl commands or scripts for Jira automation. Use when authenticating to Jira Cloud (API token, OAuth 2.0) or Data Center (PAT, Bearer token). Use when searching issues via REST with JQL. Use when working with Jira Agile API for boards, sprints, epics, or backlog operations. Use when constructing ADF (Atlassian Document Format) JSON for Cloud API v3. Use when handling pagination, error responses, rate limits, bulk operations, or webhooks. Use when working with Jira Service Management (JSM) API for service desks, queues, SLA, customers, organizations, or customer requests. Use when managing watchers, votes, remote links, permissions, workflows, dashboards, screens, groups, roles, or notification schemes via API. Use when working with Jira Assets/CMDB API."
---

# Jira REST API Reference

## Overview

Complete reference for Jira REST API — Cloud (v3) and Data Center/Server (v2). Covers authentication, core endpoints, Agile API, ADF format, pagination, rate limiting, and error handling.

**Core principle:** Jira Cloud uses REST API v3 with ADF (JSON) for rich text. Data Center/Server uses REST API v2 with wiki markup. Authentication differs by platform.

## When to Use

- Making HTTP requests to Jira REST API (create/read/update/delete issues)
- Authenticating to Jira Cloud or Data Center API
- Building automation scripts that interact with Jira
- Working with Agile API (boards, sprints, epics)
- Constructing ADF JSON for Cloud API v3 descriptions/comments
- Handling pagination, rate limits, or bulk operations

## Quick Reference - Platform Differences

| Feature         | Jira Cloud                          | Jira Data Center/Server        |
| --------------- | ----------------------------------- | ------------------------------ |
| **API version** | v3 (recommended), v2                | v2 only                        |
| **Base URL**    | `{domain}.atlassian.net/rest/api/3` | `{host}/rest/api/2`            |
| **Auth**        | API token (Basic) or OAuth 2.0 3LO  | Personal Access Token (Bearer) |
| **Rich text**   | ADF (JSON)                          | Wiki markup (string)           |
| **User ID**     | `accountId`                         | `username` or `userKey`        |
| **Rate limits** | Points-based (March 2026)           | Configurable per-instance      |
| **Agile API**   | `/rest/agile/1.0/`                  | `/rest/agile/1.0/`             |

## Quick Reference - Authentication

**IMPORTANT: Always use explicit Authorization header.** Do NOT use `curl -u` or `curl --user` — Atlassian API tokens contain special characters (`=`, `+`, `/`) that break shell argument parsing.

### Cloud — API Token (Basic Auth)

```bash
# Setup auth once (use in all requests)
JIRA_AUTH=$(echo -n "user@example.com:API_TOKEN" | base64)
JIRA_URL="https://your-domain.atlassian.net"

curl -s -H "Authorization: Basic ${JIRA_AUTH}" \
  -H "Content-Type: application/json" \
  "${JIRA_URL}/rest/api/3/issue/PROJ-123"
```

### Cloud — OAuth 2.0 (Bearer)

```bash
curl -s -H "Authorization: Bearer ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  "https://api.atlassian.com/ex/jira/{cloudId}/rest/api/3/issue/PROJ-123"
```

### Data Center — Personal Access Token (Bearer)

```bash
curl -s -H "Authorization: Bearer YOUR_PAT" \
  -H "Content-Type: application/json" \
  "https://jira.example.com/rest/api/2/issue/PROJ-123"
```

### For Large Payloads (ADF JSON)

```bash
# Write JSON payload to file, then reference with -d @
curl -s -X POST \
  -H "Authorization: Basic ${JIRA_AUTH}" \
  -H "Content-Type: application/json" \
  -d @payload.json \
  "${JIRA_URL}/rest/api/3/issue"
```

## Quick Reference - Core Endpoints

| Operation              | Method   | Endpoint                                       |
| ---------------------- | -------- | ---------------------------------------------- |
| **Create issue**       | `POST`   | `/rest/api/3/issue`                            |
| **Get issue**          | `GET`    | `/rest/api/3/issue/{issueIdOrKey}`             |
| **Update issue**       | `PUT`    | `/rest/api/3/issue/{issueIdOrKey}`             |
| **Delete issue**       | `DELETE` | `/rest/api/3/issue/{issueIdOrKey}`             |
| **Transition issue**   | `POST`   | `/rest/api/3/issue/{issueIdOrKey}/transitions` |
| **Search (JQL)**       | `POST`   | `/rest/api/3/search/jql`                       |
| **Add comment**        | `POST`   | `/rest/api/3/issue/{issueIdOrKey}/comment`     |
| **Add attachment**     | `POST`   | `/rest/api/3/issue/{issueIdOrKey}/attachments` |
| **Add worklog**        | `POST`   | `/rest/api/3/issue/{issueIdOrKey}/worklog`     |
| **Get transitions**    | `GET`    | `/rest/api/3/issue/{issueIdOrKey}/transitions` |
| **List projects**      | `GET`    | `/rest/api/3/project`                          |
| **Get current user**   | `GET`    | `/rest/api/3/myself`                           |
| **Search users**       | `GET`    | `/rest/api/3/user/search?query=john`           |
| **Get all fields**     | `GET`    | `/rest/api/3/field`                            |
| **Create filter**      | `POST`   | `/rest/api/3/filter`                           |
| **Bulk create issues** | `POST`   | `/rest/api/3/issue/bulk`                       |
| **Bulk transition**    | `POST`   | `/rest/api/3/bulk/issues/transition`           |
| **Register webhook**   | `POST`   | `/rest/api/3/webhook`                          |

### Agile API Endpoints

| Operation            | Method | Endpoint                                  |
| -------------------- | ------ | ----------------------------------------- |
| **List boards**      | `GET`  | `/rest/agile/1.0/board`                   |
| **Get board issues** | `GET`  | `/rest/agile/1.0/board/{boardId}/issue`   |
| **List sprints**     | `GET`  | `/rest/agile/1.0/board/{boardId}/sprint`  |
| **Create sprint**    | `POST` | `/rest/agile/1.0/sprint`                  |
| **Get sprint**       | `GET`  | `/rest/agile/1.0/sprint/{sprintId}`       |
| **Move to sprint**   | `POST` | `/rest/agile/1.0/sprint/{sprintId}/issue` |
| **Move to backlog**  | `POST` | `/rest/agile/1.0/backlog/issue`           |
| **Get epic issues**  | `GET`  | `/rest/agile/1.0/epic/{epicId}/issue`     |
| **Move to epic**     | `POST` | `/rest/agile/1.0/epic/{epicId}/issue`     |

## Quick Reference - Common Operations

### Create Issue (Cloud v3 with ADF)

```json
POST /rest/api/3/issue
{
  "fields": {
    "project": { "key": "PROJ" },
    "issuetype": { "name": "Bug" },
    "summary": "Login page returns 500",
    "description": {
      "version": 1,
      "type": "doc",
      "content": [
        {
          "type": "paragraph",
          "content": [{ "type": "text", "text": "Steps to reproduce..." }]
        }
      ]
    },
    "assignee": { "accountId": "5b10a..." },
    "priority": { "name": "High" },
    "labels": ["backend", "urgent"]
  }
}
```

### Create Issue (DC/Server v2 with wiki markup)

```json
POST /rest/api/2/issue
{
  "fields": {
    "project": { "key": "PROJ" },
    "issuetype": { "name": "Bug" },
    "summary": "Login page returns 500",
    "description": "h3. Steps to reproduce\n# Go to login page\n# Enter credentials\n# Click Submit\n\n{code}Error 500{code}",
    "assignee": { "name": "john.doe" },
    "priority": { "name": "High" }
  }
}
```

### Search with JQL

```json
POST /rest/api/3/search/jql
{
  "jql": "project = PROJ AND status = 'In Progress' AND assignee = currentUser()",
  "maxResults": 50,
  "fields": ["summary", "status", "assignee", "priority"],
  "nextPageToken": null
}
```

### Transition Issue (Change Status)

```bash
# 1. Get available transitions
GET /rest/api/3/issue/PROJ-123/transitions

# 2. Execute transition
POST /rest/api/3/issue/PROJ-123/transitions
{
  "transition": { "id": "31" },
  "fields": { "resolution": { "name": "Done" } }
}
```

## Pagination

**Cloud (2026):** Use `nextPageToken` (NOT `startAt` — deprecated).

```json
// First request
POST /rest/api/3/search/jql
{ "jql": "project = PROJ", "maxResults": 50 }

// Response includes nextPageToken
{ "maxResults": 50, "total": 237, "nextPageToken": "eyJ...", "issues": [...] }

// Next page
POST /rest/api/3/search/jql
{ "jql": "project = PROJ", "maxResults": 50, "nextPageToken": "eyJ..." }
```

**DC/Server & Agile API:** Use `startAt` + `maxResults`.

```
GET /rest/agile/1.0/board?startAt=50&maxResults=50
```

## Error Handling

| Code | Meaning           | Common Cause                              |
| ---- | ----------------- | ----------------------------------------- |
| 400  | Bad Request       | Invalid JSON, missing required fields     |
| 401  | Unauthorized      | Invalid/expired credentials               |
| 403  | Forbidden         | No permission for operation               |
| 404  | Not Found         | Issue/project doesn't exist               |
| 409  | Conflict          | Issue state prevents operation            |
| 429  | Too Many Requests | Rate limit exceeded — check `Retry-After` |

```json
// Error response format
{
  "errorMessages": ["Issue Does Not Exist"],
  "errors": { "summary": "Field 'summary' is required" }
}
```

## Rate Limiting (March 2, 2026)

**Applies to:** Forge, Connect, OAuth 2.0 apps. **NOT** API token traffic.

| Limit Type          | Details                                    |
| ------------------- | ------------------------------------------ |
| **Points quota**    | 65,000 pts/hr (default), 1 pt/request base |
| **Request rate**    | GET/POST: 100/sec, PUT/DELETE: 50/sec      |
| **Per-issue write** | 20 writes/2sec, 100 writes/30sec           |

**Response headers:** `Retry-After`, `RateLimit-Remaining`, `RateLimit-Reset`

**Best practices:** Request only needed fields, use bulk operations, cache with ETags, implement exponential backoff.

## Breaking Changes 2025-2026

| Change                           | Migration                    |
| -------------------------------- | ---------------------------- |
| Old `/rest/api/3/search` removed | Use `/rest/api/3/search/jql` |
| `startAt` deprecated (Cloud)     | Use `nextPageToken`          |
| `username`/`userKey` removed     | Use `accountId`              |
| Connect app registration ending  | Migrate to Forge platform    |
| Project type change deprecated   | No longer supported via API  |

## Common Mistakes

### Curl & Shell Pitfalls

| Mistake                                              | Fix                                                                                                                                                                  |
| ---------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Using `curl -u` or `--user` with API tokens          | **NEVER use `-u`.** Atlassian tokens contain `=`, `+`, `/` that break shell parsing. Always use: `-H "Authorization: Basic $(echo -n 'email:token' \| base64)"`      |
| Inline JSON with complex ADF content                 | Use file-based approach: write JSON to file with Python/jq, then `curl -d @payload.json`. Avoids shell quoting issues with nested ADF structures                    |
| Shell variables with special chars in curl args      | Store auth in a variable first: `AUTH=$(echo -n 'e:t' \| base64)` then reference `${AUTH}` in double-quoted strings                                                 |
| Using single quotes around URLs with shell variables | Single quotes prevent variable expansion. Use double quotes: `"${JIRA_URL}/rest/api/3/issue"` not `'${JIRA_URL}/...'`                                                |

### API Pitfalls

| Mistake                                                  | Fix                                                       |
| -------------------------------------------------------- | --------------------------------------------------------- |
| Using wiki markup in Cloud v3 description field          | Use ADF JSON format (see `adf-reference.md`)              |
| Using `accountId` in DC/Server                           | Use `name` field: `"assignee": {"name": "john"}`          |
| Using `startAt` for Cloud search pagination              | Use `nextPageToken` from response                         |
| Missing `Content-Type: application/json` header          | Always include for POST/PUT requests                      |
| Using GET for complex JQL search                         | Use POST to avoid URL length limits                       |
| Not handling 429 rate limit responses                    | Check `Retry-After` header, implement exponential backoff |
| Sending `username` in Cloud API                          | Use `accountId` — username removed from Cloud API         |
| Forgetting `X-Atlassian-Token: no-check` for attachments | Required header for multipart file uploads                |

## Reference Files

| File                     | Contents                                                                                                                                                                                                                                          |
| ------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `rest-api-reference.md`  | Core API: Issues, Search, Comments, Attachments, Worklogs, Projects, Users, Agile, Bulk, Webhooks, Filters, Fields                                                                                                                                |
| `adf-reference.md`       | ADF (Atlassian Document Format) JSON: all block/inline nodes, marks, examples, wiki→ADF conversion                                                                                                                                                |
| `admin-api-reference.md` | Admin/Config: Issue Types, Statuses, Priorities, Resolutions, Components, Versions, Watchers, Votes, Properties, Remote Links, Permissions, Workflows, Dashboards, Screens, Groups, Roles, Notifications, Labels, Custom Fields, Jira Expressions |
| `jsm-api-reference.md`   | Jira Service Management: Service Desks, Request Types, Customer Requests, Queues, SLA, Customers, Organizations, Knowledge Base, Feedback, Assets/CMDB, JSM Ops                                                                                   |
