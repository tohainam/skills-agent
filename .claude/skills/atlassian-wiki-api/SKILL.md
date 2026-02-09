---
name: atlassian-wiki-api
description: "Use when making HTTP requests to Confluence REST API (v1 or v2). Use when creating, reading, updating, or deleting Confluence pages, blog posts, comments, attachments, spaces, labels, whiteboards, databases, folders, or smart links via API. Use when building curl commands or scripts for Confluence automation. Use when authenticating to Confluence Cloud or Data Center API. Use when searching Confluence content with CQL queries. Use when encountering /wiki/rest/api/ or /wiki/api/v2/ endpoints. Use when working with Confluence API pagination, error handling, rate limits, space permissions, classification levels, or content redactions."
---

# Confluence Wiki REST API

## Overview

Confluence provides **two REST API versions**: V1 (legacy, stable) and V2 (modern, faster). Both coexist and are actively supported. V2 offers granular endpoints with up to 30x faster bulk operations.

**This skill covers:** Authentication, endpoints, request/response formats, CQL search, pagination, and error handling.

## When to Use

- Making API calls to Confluence (create/read/update/delete content)
- Building automation scripts for Confluence page management
- Searching Confluence content with CQL
- Managing spaces, labels, attachments, comments via API
- Authenticating to Confluence Cloud or Data Center
- Handling pagination, rate limits, error responses

## Quick Reference

| Action              | V1 Endpoint                                         | V2 Endpoint                                                |
| ------------------- | --------------------------------------------------- | ---------------------------------------------------------- |
| Create page         | `POST /wiki/rest/api/content`                       | `POST /wiki/api/v2/pages`                                  |
| Get page            | `GET /wiki/rest/api/content/{id}`                   | `GET /wiki/api/v2/pages/{id}`                              |
| Update page         | `PUT /wiki/rest/api/content/{id}`                   | `PUT /wiki/api/v2/pages/{id}`                              |
| Delete page         | `DELETE /wiki/rest/api/content/{id}`                | `DELETE /wiki/api/v2/pages/{id}`                           |
| List pages in space | `GET /wiki/rest/api/content?spaceKey=KEY`           | `GET /wiki/api/v2/spaces/{id}/pages`                       |
| Search (CQL)        | `GET /wiki/rest/api/search?cql=...`                 | `GET /wiki/rest/api/search?cql=...`                        |
| Upload attachment   | `POST /wiki/rest/api/content/{id}/child/attachment` | `POST /wiki/api/v2/pages/{id}/attachments`                 |
| Add comment         | `POST /wiki/rest/api/content` (type=comment)        | `POST /wiki/api/v2/pages/{id}/footer-comments`             |
| Manage labels       | `POST /wiki/rest/api/content/{id}/label`            | `GET/POST /wiki/api/v2/pages/{id}/labels`                  |
| Get space           | `GET /wiki/rest/api/space/{key}`                    | `GET /wiki/api/v2/spaces/{id}`                             |
| Create whiteboard   | —                                                   | `POST /wiki/api/v2/whiteboards`                            |
| Create database     | —                                                   | `POST /wiki/api/v2/databases`                              |
| Create folder       | —                                                   | `POST /wiki/api/v2/folders`                                |
| Create smart link   | —                                                   | `POST /wiki/api/v2/smart-links`                            |
| Classification      | —                                                   | `GET/PUT/DEL /wiki/api/v2/pages/{id}/classification-level` |
| Space permissions   | `POST /wiki/rest/api/space/{key}/permission`        | `GET /wiki/api/v2/spaces/{id}/permissions`                 |
| Space roles         | —                                                   | `CRUD /wiki/api/v2/spaces/{id}/roles`                      |
| User lookup         | `GET /wiki/rest/api/user?accountId=...`             | `GET /wiki/api/v2/users/{id}`                              |
| Data policies       | —                                                   | `GET /wiki/api/v2/data-policies`                           |
| Redactions          | —                                                   | `POST /wiki/api/v2/pages/{id}/redactions`                  |

## Authentication

See `api-reference.md` for full authentication details.

**IMPORTANT: Always use explicit Authorization header.** Do NOT use `curl -u` or `curl --user` — Atlassian API tokens contain special characters (`=`, `+`, `/`) that break shell argument parsing.

**Correct auth pattern (always use this):**

```bash
# Step 1: Build auth header (do this once per script)
CONFLUENCE_AUTH=$(echo -n 'email@domain.com:API_TOKEN' | base64)

# Step 2: Use -H flag for all requests
curl -s -H "Authorization: Basic ${CONFLUENCE_AUTH}" \
  -H "Content-Type: application/json" \
  "https://your-domain.atlassian.net/wiki/rest/api/content"
```

**OAuth 2.0 Bearer Token:**

```bash
curl -s -H "Authorization: Bearer ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  "https://your-domain.atlassian.net/wiki/rest/api/content"
```

**For large payloads, use file-based approach:**

```bash
# Write JSON payload to file first, then reference with -d @
curl -s -X PUT \
  -H "Authorization: Basic ${CONFLUENCE_AUTH}" \
  -H "Content-Type: application/json" \
  -d @payload.json \
  "https://your-domain.atlassian.net/wiki/rest/api/content/PAGE_ID"
```

**API Token:** Generate at https://id.atlassian.com/manage/api-tokens

## V1 vs V2 — When to Use Which

| Criteria         | V1                              | V2                               |
| ---------------- | ------------------------------- | -------------------------------- |
| Stability        | Mature, stable                  | Newer, actively developed        |
| Performance      | Standard                        | Up to 30x faster for bulk        |
| Pagination       | Offset-based (`start`, `limit`) | Cursor-based (`cursor`, `limit`) |
| Content model    | Generic (`type` field)          | Separate endpoints per type      |
| Body format      | `storage`, `wiki`               | `storage`, `atlas_doc_format`    |
| Search (CQL)     | Full support                    | Uses V1 search endpoint          |
| Space operations | By space key                    | By space ID                      |
| Recommendation   | Scripts, Data Center            | New Cloud integrations           |

## Core Operations — V1 API

See `api-reference.md` for complete endpoint details with all parameters.

**Setup auth once (use in all examples below):**

```bash
CONFLUENCE_AUTH=$(echo -n 'email@domain.com:API_TOKEN' | base64)
BASE_URL="https://domain.atlassian.net"
```

### Create Page

```bash
curl -s -X POST \
  -H "Authorization: Basic ${CONFLUENCE_AUTH}" \
  -H "Content-Type: application/json" \
  "${BASE_URL}/wiki/rest/api/content" \
  -d '{
    "type": "page",
    "title": "Page Title",
    "space": {"key": "SPACEKEY"},
    "ancestors": [{"id": "PARENT_PAGE_ID"}],
    "body": {
      "storage": {
        "value": "<p>Page content</p>",
        "representation": "storage"
      }
    }
  }'
```

### Update Page (version increment required)

```bash
# Step 1: Get current version
VERSION=$(curl -s \
  -H "Authorization: Basic ${CONFLUENCE_AUTH}" \
  "${BASE_URL}/wiki/rest/api/content/PAGE_ID?expand=version" \
  | python3 -c "import sys,json; print(json.load(sys.stdin)['version']['number'])")

# Step 2: Update with incremented version
curl -s -X PUT \
  -H "Authorization: Basic ${CONFLUENCE_AUTH}" \
  -H "Content-Type: application/json" \
  "${BASE_URL}/wiki/rest/api/content/PAGE_ID" \
  -d "{
    \"id\": \"PAGE_ID\",
    \"type\": \"page\",
    \"title\": \"Updated Title\",
    \"version\": {\"number\": $((VERSION + 1))},
    \"body\": {
      \"storage\": {
        \"value\": \"<p>Updated content</p>\",
        \"representation\": \"storage\"
      }
    }
  }"
```

**For large HTML content, use file-based payload:**

```bash
# Create payload.json via Python (handles escaping properly)
python3 -c "
import json
html = open('content.html').read()
payload = {
    'id': 'PAGE_ID', 'type': 'page', 'title': 'Title',
    'version': {'number': VERSION + 1},
    'body': {'storage': {'value': html, 'representation': 'storage'}}
}
json.dump(payload, open('payload.json', 'w'))
"

curl -s -X PUT \
  -H "Authorization: Basic ${CONFLUENCE_AUTH}" \
  -H "Content-Type: application/json" \
  -d @payload.json \
  "${BASE_URL}/wiki/rest/api/content/PAGE_ID"
```

### Get Page with Body

```bash
curl -s -H "Authorization: Basic ${CONFLUENCE_AUTH}" \
  "${BASE_URL}/wiki/rest/api/content/PAGE_ID?expand=body.storage,version"
```

## Core Operations — V2 API

### Create Page

```bash
curl -s -X POST \
  -H "Authorization: Basic ${CONFLUENCE_AUTH}" \
  -H "Content-Type: application/json" \
  "${BASE_URL}/wiki/api/v2/pages" \
  -d '{
    "spaceId": "SPACE_ID",
    "status": "current",
    "title": "Page Title",
    "parentId": "PARENT_PAGE_ID",
    "body": {
      "representation": "storage",
      "value": "<p>Page content</p>"
    }
  }'
```

### Create Page with ADF (Atlas Doc Format)

```bash
curl -s -X POST \
  -H "Authorization: Basic ${CONFLUENCE_AUTH}" \
  -H "Content-Type: application/json" \
  "${BASE_URL}/wiki/api/v2/pages" \
  -d '{
    "spaceId": "SPACE_ID",
    "status": "current",
    "title": "ADF Page",
    "body": {
      "representation": "atlas_doc_format",
      "value": "{\"type\":\"doc\",\"content\":[{\"type\":\"paragraph\",\"content\":[{\"type\":\"text\",\"text\":\"Hello world\"}]}]}"
    }
  }'
```

**Critical:** `body.value` for `atlas_doc_format` must be a **JSON-encoded string**, not a raw object.

### Update Page (V2)

```bash
curl -s -X PUT \
  -H "Authorization: Basic ${CONFLUENCE_AUTH}" \
  -H "Content-Type: application/json" \
  "${BASE_URL}/wiki/api/v2/pages/PAGE_ID" \
  -d "{
    \"id\": \"PAGE_ID\",
    \"status\": \"current\",
    \"title\": \"Updated Title\",
    \"version\": {\"number\": $((VERSION + 1))},
    \"body\": {
      \"representation\": \"storage\",
      \"value\": \"<p>Updated content</p>\"
    }
  }"
```

## CQL Search

See `cql-reference.md` for complete CQL fields, operators, and functions.

**Common queries:**

```bash
# Search by space and type
curl -s -H "Authorization: Basic ${CONFLUENCE_AUTH}" \
  "${BASE_URL}/wiki/rest/api/search?cql=space=DEV+AND+type=page"

# Search by title
curl -s -H "Authorization: Basic ${CONFLUENCE_AUTH}" \
  "${BASE_URL}/wiki/rest/api/search?cql=title=%22My%20Page%22"

# Search by label
curl -s -H "Authorization: Basic ${CONFLUENCE_AUTH}" \
  "${BASE_URL}/wiki/rest/api/search?cql=label=important"

# Full-text search
curl -s -H "Authorization: Basic ${CONFLUENCE_AUTH}" \
  "${BASE_URL}/wiki/rest/api/search?cql=text~%22search%20term%22"

# Recent changes by current user
curl -s -H "Authorization: Basic ${CONFLUENCE_AUTH}" \
  "${BASE_URL}/wiki/rest/api/search?cql=contributor=currentUser()+AND+lastmodified>startOfWeek()"
```

## Pagination

**V1 (offset-based):**

```bash
# First page
GET /wiki/rest/api/content?limit=25&start=0
# Next page
GET /wiki/rest/api/content?limit=25&start=25
```

**V2 (cursor-based):**

```bash
# First page
GET /wiki/api/v2/pages?limit=25
# Response includes _links.next with cursor
GET /wiki/api/v2/pages?limit=25&cursor=OPAQUE_CURSOR_TOKEN
```

## Common Mistakes

### Curl & Shell Pitfalls

| Mistake                                              | Fix                                                                                                                                                                      |
| ---------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| Using `curl -u` or `--user` with API tokens          | **NEVER use `-u`.** Atlassian tokens contain `=`, `+`, `/` that break shell parsing. Always use: `-H "Authorization: Basic $(echo -n 'email:token' \| base64)"`          |
| Inline JSON with complex HTML content                | Use file-based approach: write JSON to file with Python/jq, then `curl -d @payload.json`. Avoids shell quoting issues with nested quotes, angle brackets, special chars |
| Shell variables with special chars in curl args      | Store auth in a variable first: `AUTH=$(echo -n 'e:t' \| base64)` then reference `${AUTH}` in double-quoted strings                                                     |
| Using single quotes around URLs with shell variables | Single quotes prevent variable expansion. Use double quotes: `"${BASE_URL}/wiki/rest/api/content"` not `'${BASE_URL}/...'`                                               |

### API Pitfalls

| Mistake                                                  | Fix                                                                                                                        |
| -------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------- |
| Missing version increment on update                      | Always GET current version first, then increment by 1                                                                      |
| Using V1 body format in V2                               | V2 uses `body.representation` + `body.value` (flat), V1 uses `body.storage.value` + `body.storage.representation` (nested) |
| Passing ADF as object instead of string                  | `body.value` for `atlas_doc_format` must be `JSON.stringify(adfObject)`                                                    |
| Not URL-encoding CQL                                     | CQL in query params must be URL-encoded (spaces, special chars). Use `%22` for `"`, `%20` for spaces                       |
| Using space key in V2                                    | V2 uses space ID (numeric), not space key (string)                                                                         |
| Forgetting `X-Atlassian-Token: no-check` for attachments | Required header for multipart upload endpoints                                                                             |
| Not expanding body on GET                                | Add `?expand=body.storage` (V1) or `?body-format=storage` (V2)                                                             |
| Ignoring rate limits                                     | New point-based system: 1 point/request + extras. Check `Beta-RateLimit` headers                                           |

## 2025-2026 API Changes

| Date    | Change                                                               |
| ------- | -------------------------------------------------------------------- |
| 2026-02 | Point-based rate limit headers (`Beta-RateLimit-Policy`) now in beta |
| 2026-03 | Point-based rate limit enforcement starts March 2, 2026              |
| 2026-06 | Convert Content Body v1 API removal (extended to June 2, 2026)       |
| 2026-06 | `cleanHistory` field deprecated in Content Redaction API             |
| 2026-01 | New `include-public-link` parameter for Get Page by ID (V2)          |
| 2026-04 | `/download/attachments` internal API token access removal            |

## File Reference

- **api-reference.md** — Complete V1 and V2 endpoint reference with all parameters, scopes, response schemas
- **cql-reference.md** — Complete CQL fields, operators, functions, and example queries

## Official Documentation Links

Keep these links for future reference and updates:

**API Reference (primary):**

- V2 API: https://developer.atlassian.com/cloud/confluence/rest/v2/intro/
- V2 Endpoints: https://developer.atlassian.com/cloud/confluence/rest/v2/
- V1 Content API: https://developer.atlassian.com/cloud/confluence/rest/v1/api-group-content/
- REST API Examples: https://developer.atlassian.com/cloud/confluence/rest-api-examples/

**Endpoint Groups (V2):**

- Page: https://developer.atlassian.com/cloud/confluence/rest/v2/api-group-page/
- Blog Post: https://developer.atlassian.com/cloud/confluence/rest/v2/api-group-blog-post/
- Comment: https://developer.atlassian.com/cloud/confluence/rest/v2/api-group-comment/
- Attachment: https://developer.atlassian.com/cloud/confluence/rest/v2/api-group-attachment/
- Space: https://developer.atlassian.com/cloud/confluence/rest/v2/api-group-space/
- Space Permissions: https://developer.atlassian.com/cloud/confluence/rest/v2/api-group-space-permissions/
- Space Properties: https://developer.atlassian.com/cloud/confluence/rest/v2/api-group-space-properties/
- Space Roles: https://developer.atlassian.com/cloud/confluence/rest/v2/api-group-space-roles/
- Label: https://developer.atlassian.com/cloud/confluence/rest/v2/api-group-label/
- Whiteboard: https://developer.atlassian.com/cloud/confluence/rest/v2/api-group-whiteboard/
- Database: https://developer.atlassian.com/cloud/confluence/rest/v2/api-group-database/
- Folder: https://developer.atlassian.com/cloud/confluence/rest/v2/api-group-folder/
- Smart Link: https://developer.atlassian.com/cloud/confluence/rest/v2/api-group-smart-link/
- Custom Content: https://developer.atlassian.com/cloud/confluence/rest/v2/api-group-custom-content/
- Classification Level: https://developer.atlassian.com/cloud/confluence/rest/v2/api-group-classification-level/
- Data Policies: https://developer.atlassian.com/cloud/confluence/rest/v2/api-group-data-policies/
- Task: https://developer.atlassian.com/cloud/confluence/rest/v2/api-group-task/
- User: https://developer.atlassian.com/cloud/confluence/rest/v2/api-group-user/
- Version: https://developer.atlassian.com/cloud/confluence/rest/v2/api-group-version/
- Ancestors: https://developer.atlassian.com/cloud/confluence/rest/v2/api-group-ancestors/
- Children: https://developer.atlassian.com/cloud/confluence/rest/v2/api-group-children/
- Descendants: https://developer.atlassian.com/cloud/confluence/rest/v2/api-group-descendants/
- Content Properties: https://developer.atlassian.com/cloud/confluence/rest/v2/api-group-content-properties/
- Like: https://developer.atlassian.com/cloud/confluence/rest/v2/api-group-like/
- Operation: https://developer.atlassian.com/cloud/confluence/rest/v2/api-group-operation/

**Authentication & Security:**

- Basic Auth: https://developer.atlassian.com/cloud/confluence/basic-auth-for-rest-apis/
- OAuth 2.0 (3LO): https://developer.atlassian.com/cloud/confluence/oauth-2-3lo-apps/
- OAuth Scopes: https://developer.atlassian.com/cloud/confluence/scopes-for-oauth-2-3LO-and-forge-apps/
- Security Overview: https://developer.atlassian.com/cloud/confluence/security-overview/

**Search & CQL:**

- CQL Reference: https://developer.atlassian.com/cloud/confluence/advanced-searching-using-cql/
- CQL Fields: https://developer.atlassian.com/cloud/confluence/cql-fields/
- CQL Functions: https://developer.atlassian.com/cloud/confluence/cql-functions/
- Text Search: https://developer.atlassian.com/cloud/confluence/performing-text-searches-using-cql/

**Changelog & Updates:**

- Changelog: https://developer.atlassian.com/cloud/confluence/changelog/
- API Token Management: https://id.atlassian.com/manage/api-tokens

**Data Center (self-hosted):**

- DC REST API: https://developer.atlassian.com/server/confluence/confluence-server-rest-api/
- DC REST API Examples: https://developer.atlassian.com/server/confluence/confluence-rest-api-examples/
