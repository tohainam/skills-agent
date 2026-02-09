# Confluence REST API — Complete Endpoint Reference

## Base URLs

```
Cloud V1:  https://{domain}.atlassian.net/wiki/rest/api/
Cloud V2:  https://{domain}.atlassian.net/wiki/api/v2/
Data Center: https://{your-server}/rest/api/
```

## Authentication

### Basic Auth (Cloud)

Use Atlassian account email + API token (NOT password).

**IMPORTANT: Always use explicit Authorization header.** Do NOT use `curl -u` or `curl --user` — Atlassian API tokens contain special characters (`=`, `+`, `/`) that break shell argument parsing and cause "blank argument" errors.

```bash
# Generate token: https://id.atlassian.com/manage/api-tokens

# CORRECT: Always use explicit Authorization header
CONFLUENCE_AUTH=$(echo -n "email@domain.com:API_TOKEN" | base64)
BASE_URL="https://domain.atlassian.net"

curl -s -H "Authorization: Basic ${CONFLUENCE_AUTH}" \
  -H "Content-Type: application/json" \
  "${BASE_URL}/wiki/rest/api/content"
```

```bash
# WRONG — DO NOT USE (breaks with special chars in token):
# curl -u email@domain.com:API_TOKEN ...
# curl --user "${EMAIL}:${TOKEN}" ...
```

### Basic Auth (Data Center)

Use username + password directly. Even on Data Center, prefer the explicit header approach for consistency:

```bash
DC_AUTH=$(echo -n "admin:password" | base64)
curl -s -H "Authorization: Basic ${DC_AUTH}" \
  "https://your-server/rest/api/content"
```

### OAuth 2.0 (3LO) — Cloud Apps

```bash
curl -H "Authorization: Bearer ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  "https://domain.atlassian.net/wiki/rest/api/content"
```

### OAuth 2.0 Scopes

**Classic scopes (recommended):**

| Scope                                    | Access                               |
| ---------------------------------------- | ------------------------------------ |
| `read:confluence-content.all`            | Read all content including body      |
| `read:confluence-content.summary`        | Read content without body            |
| `read:confluence-space.summary`          | Read space summaries                 |
| `read:confluence-user`                   | Read user info                       |
| `read:confluence-groups`                 | Read groups                          |
| `write:confluence-content`               | Create/update pages, blogs, comments |
| `write:confluence-space`                 | Create/update/delete spaces          |
| `write:confluence-file`                  | Upload attachments                   |
| `write:confluence-props`                 | Modify content properties            |
| `search:confluence`                      | Search content                       |
| `readonly:content.attachment:confluence` | Download attachments                 |
| `manage:confluence-configuration`        | Admin settings                       |

**Granular scopes (V2):**

| Scope                          | Access                   |
| ------------------------------ | ------------------------ |
| `read:page:confluence`         | Read pages               |
| `write:page:confluence`        | Create/update pages      |
| `delete:page:confluence`       | Delete pages             |
| `read:blogpost:confluence`     | Read blog posts          |
| `write:blogpost:confluence`    | Create/update blog posts |
| `read:comment:confluence`      | Read comments            |
| `write:comment:confluence`     | Create/update comments   |
| `read:attachment:confluence`   | Read attachments         |
| `delete:attachment:confluence` | Delete attachments       |
| `read:space:confluence`        | Read spaces              |
| `write:space:confluence`       | Create/update spaces     |
| `read:label:confluence`        | Read labels              |
| `write:label:confluence`       | Add/remove labels        |

### Admin Key (Premium/Enterprise Cloud)

```bash
curl -H "Atl-Confluence-With-Admin-Key: true" \
  -H "Authorization: Bearer ACCESS_TOKEN" \
  "https://domain.atlassian.net/wiki/api/v2/pages/PAGE_ID"
```

---

## V1 API Endpoints

### Content — CRUD

#### Create Content

```
POST /wiki/rest/api/content
```

**Request body:**

```json
{
  "type": "page",
  "title": "Page Title",
  "space": { "key": "SPACEKEY" },
  "ancestors": [{ "id": "PARENT_PAGE_ID" }],
  "body": {
    "storage": {
      "value": "<p>HTML content</p>",
      "representation": "storage"
    }
  },
  "metadata": {
    "labels": [{ "name": "my-label", "prefix": "global" }]
  }
}
```

**Content types:** `page`, `blogpost`, `comment`

**Body representations:** `storage` (XHTML), `wiki` (wiki markup), `editor` (editor format)

**Using wiki markup:**

```json
{
  "body": {
    "wiki": {
      "value": "h1. Title\n\nParagraph with *bold*",
      "representation": "wiki"
    }
  }
}
```

**Response:** Full content object with `id`, `type`, `title`, `space`, `version`, `_links`

#### Get Content by ID

```
GET /wiki/rest/api/content/{id}
```

**Query parameters:**

| Parameter | Type   | Description                                                                                                                                                                                                                  |
| --------- | ------ | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `expand`  | string | Comma-separated: `body.storage`, `body.view`, `version`, `space`, `history`, `ancestors`, `children.page`, `children.comment`, `children.attachment`, `metadata.labels`, `metadata.properties`, `operations`, `restrictions` |
| `status`  | string | `current`, `draft`, `trashed`                                                                                                                                                                                                |
| `version` | int    | Specific version number                                                                                                                                                                                                      |

**Example:**

```bash
curl -s -H "Authorization: Basic ${CONFLUENCE_AUTH}" \
  "https://domain.atlassian.net/wiki/rest/api/content/12345?expand=body.storage,version,space,metadata.labels"
```

**Response structure:**

```json
{
  "id": "12345",
  "type": "page",
  "title": "Page Title",
  "space": { "key": "DEV", "name": "Development" },
  "version": { "number": 5, "when": "2025-01-15T10:30:00Z" },
  "body": {
    "storage": {
      "value": "<p>Content</p>",
      "representation": "storage"
    }
  },
  "metadata": {
    "labels": {
      "results": [{ "name": "important", "prefix": "global" }]
    }
  },
  "_links": {
    "webui": "/spaces/DEV/pages/12345",
    "self": "https://domain.atlassian.net/wiki/rest/api/content/12345"
  }
}
```

#### Update Content

```
PUT /wiki/rest/api/content/{id}
```

**Request body:**

```json
{
  "id": "12345",
  "type": "page",
  "title": "Updated Title",
  "version": { "number": 6, "message": "Updated via API" },
  "body": {
    "storage": {
      "value": "<p>Updated content</p>",
      "representation": "storage"
    }
  }
}
```

**Critical:** `version.number` must be current version + 1. Get current version first.

#### Delete Content

```
DELETE /wiki/rest/api/content/{id}
```

**Query parameters:**

| Parameter | Type   | Description                            |
| --------- | ------ | -------------------------------------- |
| `status`  | string | `current` (trash) or `trashed` (purge) |

**Response:** `204 No Content`

#### List Content

```
GET /wiki/rest/api/content
```

**Query parameters:**

| Parameter  | Type   | Description                       |
| ---------- | ------ | --------------------------------- |
| `type`     | string | `page`, `blogpost`                |
| `spaceKey` | string | Filter by space                   |
| `title`    | string | Filter by exact title             |
| `status`   | string | `current`, `draft`, `trashed`     |
| `expand`   | string | Fields to expand                  |
| `start`    | int    | Offset (0-based)                  |
| `limit`    | int    | Max results (default 25, max 250) |
| `orderby`  | string | Sort field                        |

### Content — Children & Descendants

```
GET /wiki/rest/api/content/{id}/child/page
GET /wiki/rest/api/content/{id}/child/comment
GET /wiki/rest/api/content/{id}/child/attachment
GET /wiki/rest/api/content/{id}/descendant/page
```

### Attachments

#### Upload Attachment

```
POST /wiki/rest/api/content/{id}/child/attachment
```

**Headers:** `X-Atlassian-Token: no-check` (required), `Content-Type: multipart/form-data`

```bash
curl -s -X POST \
  -H "Authorization: Basic ${CONFLUENCE_AUTH}" \
  -H "X-Atlassian-Token: no-check" \
  -F "file=@/path/to/file.pdf" \
  -F "comment=File description" \
  "https://domain.atlassian.net/wiki/rest/api/content/12345/child/attachment"
```

#### Update Attachment

```
POST /wiki/rest/api/content/{id}/child/attachment/{attachmentId}/data
```

```bash
curl -s -X POST \
  -H "Authorization: Basic ${CONFLUENCE_AUTH}" \
  -H "X-Atlassian-Token: no-check" \
  -F "file=@/path/to/updated-file.pdf" \
  "https://domain.atlassian.net/wiki/rest/api/content/12345/child/attachment/att67890/data"
```

### Labels

```
GET  /wiki/rest/api/content/{id}/label
POST /wiki/rest/api/content/{id}/label
DELETE /wiki/rest/api/content/{id}/label/{label}
```

**Add labels:**

```bash
curl -s -X POST \
  -H "Authorization: Basic ${CONFLUENCE_AUTH}" \
  -H "Content-Type: application/json" \
  -d '[{"name":"important","prefix":"global"},{"name":"api","prefix":"global"}]' \
  "https://domain.atlassian.net/wiki/rest/api/content/12345/label"
```

### Comments

**Create comment (V1 uses content endpoint with type=comment):**

```json
{
  "type": "comment",
  "container": { "id": "PAGE_ID", "type": "page" },
  "body": {
    "storage": {
      "value": "<p>Comment text</p>",
      "representation": "storage"
    }
  }
}
```

**Inline comment (with selection):**

```json
{
  "type": "comment",
  "container": { "id": "PAGE_ID", "type": "page" },
  "extensions": {
    "inlineProperties": {
      "originalSelection": "selected text"
    }
  },
  "body": {
    "storage": {
      "value": "<p>Inline comment</p>",
      "representation": "storage"
    }
  }
}
```

### Spaces

```
GET    /wiki/rest/api/space
GET    /wiki/rest/api/space/{spaceKey}
POST   /wiki/rest/api/space
PUT    /wiki/rest/api/space/{spaceKey}
DELETE /wiki/rest/api/space/{spaceKey}
```

**Create space:**

```json
{
  "key": "DEV",
  "name": "Development",
  "type": "global",
  "description": {
    "plain": {
      "value": "Development team space",
      "representation": "plain"
    }
  }
}
```

### Content Properties

```
GET    /wiki/rest/api/content/{id}/property
GET    /wiki/rest/api/content/{id}/property/{key}
POST   /wiki/rest/api/content/{id}/property
PUT    /wiki/rest/api/content/{id}/property/{key}
DELETE /wiki/rest/api/content/{id}/property/{key}
```

**Set property:**

```json
{
  "key": "my-app-config",
  "value": {
    "setting1": true,
    "setting2": "value"
  }
}
```

### Content Body Conversion

```
POST /wiki/rest/api/contentbody/convert/{to}
```

**Convert wiki markup to storage:**

```bash
curl -s -X POST \
  -H "Authorization: Basic ${CONFLUENCE_AUTH}" \
  -H "Content-Type: application/json" \
  -d '{"value":"h1. Title\n*bold*","representation":"wiki"}' \
  "https://domain.atlassian.net/wiki/rest/api/contentbody/convert/storage"
```

**Note:** This endpoint is deprecated — removal extended to June 2, 2026. Migrate to async convert endpoint.

### Search

```
GET /wiki/rest/api/search?cql={CQL_QUERY}
GET /wiki/rest/api/content/search?cql={CQL_QUERY}
```

**Query parameters:**

| Parameter               | Type   | Description                  |
| ----------------------- | ------ | ---------------------------- |
| `cql`                   | string | CQL query (URL-encoded)      |
| `cqlcontext`            | string | JSON with `spaceKey` context |
| `expand`                | string | Fields to expand             |
| `start`                 | int    | Offset                       |
| `limit`                 | int    | Max results (default 25)     |
| `includeArchivedSpaces` | bool   | Include archived spaces      |

---

## V2 API Endpoints

### Pages

#### Create Page

```
POST /wiki/api/v2/pages
Scope: write:page:confluence
```

**Request body (storage format):**

```json
{
  "spaceId": "SPACE_ID",
  "status": "current",
  "title": "Page Title",
  "parentId": "PARENT_PAGE_ID",
  "body": {
    "representation": "storage",
    "value": "<p>Page content in XHTML</p>"
  }
}
```

**Request body (ADF format):**

```json
{
  "spaceId": "SPACE_ID",
  "status": "current",
  "title": "Page Title",
  "body": {
    "representation": "atlas_doc_format",
    "value": "{\"type\":\"doc\",\"content\":[{\"type\":\"paragraph\",\"content\":[{\"type\":\"text\",\"text\":\"Hello\"}]}]}"
  }
}
```

**Critical:** ADF `value` must be a JSON-encoded **string**, not an object.

#### Get Page by ID

```
GET /wiki/api/v2/pages/{id}
Scope: read:page:confluence
```

**Query parameters:**

| Parameter               | Type   | Description                                          |
| ----------------------- | ------ | ---------------------------------------------------- |
| `body-format`           | string | `storage`, `atlas_doc_format`, `view`, `export_view` |
| `include-labels`        | bool   | Include labels                                       |
| `include-properties`    | bool   | Include content properties                           |
| `include-operations`    | bool   | Include available operations                         |
| `include-versions`      | bool   | Include version history                              |
| `include-version`       | bool   | Include current version (default: true)              |
| `include-collaborators` | bool   | Include collaborators                                |
| `include-public-link`   | bool   | Include public link data (added Jan 2026)            |

**Example:**

```bash
curl -s -H "Authorization: Basic ${CONFLUENCE_AUTH}" \
  "https://domain.atlassian.net/wiki/api/v2/pages/12345?body-format=storage&include-labels=true"
```

#### Update Page

```
PUT /wiki/api/v2/pages/{id}
Scope: write:page:confluence
```

**Request body:**

```json
{
  "id": "PAGE_ID",
  "status": "current",
  "title": "Updated Title",
  "version": {"number": CURRENT_VERSION + 1, "message": "API update"},
  "body": {
    "representation": "storage",
    "value": "<p>Updated content</p>"
  }
}
```

#### Delete Page

```
DELETE /wiki/api/v2/pages/{id}
Scope: delete:page:confluence
```

**Query parameters:**

| Parameter | Type | Description                                     |
| --------- | ---- | ----------------------------------------------- |
| `purge`   | bool | Permanently delete (skip trash). Default: false |

#### List Pages in Space

```
GET /wiki/api/v2/spaces/{id}/pages
Scope: read:page:confluence
```

**Query parameters:**

| Parameter     | Type   | Description                               |
| ------------- | ------ | ----------------------------------------- |
| `status`      | string | `current`, `archived`, `trashed`, `draft` |
| `title`       | string | Filter by title                           |
| `sort`        | string | Sort order                                |
| `cursor`      | string | Pagination cursor                         |
| `limit`       | int    | 1-250 (default 25)                        |
| `body-format` | string | Include body in specified format          |

### Blog Posts

```
POST   /wiki/api/v2/blogposts
GET    /wiki/api/v2/blogposts/{id}
PUT    /wiki/api/v2/blogposts/{id}
DELETE /wiki/api/v2/blogposts/{id}
GET    /wiki/api/v2/spaces/{id}/blogposts
```

Same body structure as pages.

### Comments

```
POST   /wiki/api/v2/pages/{id}/footer-comments
POST   /wiki/api/v2/pages/{id}/inline-comments
GET    /wiki/api/v2/footer-comments/{id}
GET    /wiki/api/v2/inline-comments/{id}
PUT    /wiki/api/v2/footer-comments/{id}
PUT    /wiki/api/v2/inline-comments/{id}
DELETE /wiki/api/v2/footer-comments/{id}
DELETE /wiki/api/v2/inline-comments/{id}
GET    /wiki/api/v2/pages/{id}/footer-comments
GET    /wiki/api/v2/pages/{id}/inline-comments
```

### Attachments

```
GET    /wiki/api/v2/attachments
GET    /wiki/api/v2/attachments/{id}
DELETE /wiki/api/v2/attachments/{id}
GET    /wiki/api/v2/pages/{id}/attachments
GET    /wiki/api/v2/blogposts/{id}/attachments
GET    /wiki/api/v2/attachments/{id}/labels
```

**Query parameters for list:**

| Parameter   | Type   | Description                      |
| ----------- | ------ | -------------------------------- |
| `sort`      | string | Sort order                       |
| `cursor`    | string | Pagination cursor                |
| `status`    | string | `current`, `archived`, `trashed` |
| `mediaType` | string | Filter by MIME type              |
| `filename`  | string | Filter by filename               |
| `limit`     | int    | 1-250 (default 50)               |

**Attachment ID format:** `att[0-9]+` (e.g., `att12345`)

### Spaces

```
GET    /wiki/api/v2/spaces
GET    /wiki/api/v2/spaces/{id}
```

**Query parameters for list:**

| Parameter | Type     | Description           |
| --------- | -------- | --------------------- |
| `keys`    | string[] | Filter by space keys  |
| `type`    | string   | `global`, `personal`  |
| `status`  | string   | `current`, `archived` |
| `sort`    | string   | Sort order            |
| `cursor`  | string   | Pagination cursor     |
| `limit`   | int      | 1-250 (default 25)    |

### Labels

```
GET  /wiki/api/v2/pages/{id}/labels
POST /wiki/api/v2/pages/{id}/labels
GET  /wiki/api/v2/labels/{id}
DELETE /wiki/api/v2/labels/{id}
```

### Ancestors, Children & Descendants

```
GET /wiki/api/v2/pages/{id}/ancestors
GET /wiki/api/v2/pages/{id}/children
GET /wiki/api/v2/pages/{id}/descendants
```

Returns hierarchy info. Children returns direct children only; descendants returns all nested content recursively.

### Content Properties

```
GET    /wiki/api/v2/pages/{id}/properties
POST   /wiki/api/v2/pages/{id}/properties
GET    /wiki/api/v2/blogposts/{id}/properties
POST   /wiki/api/v2/blogposts/{id}/properties
GET    /wiki/api/v2/custom-content/{id}/properties
POST   /wiki/api/v2/custom-content/{id}/properties
GET    /wiki/api/v2/comments/{id}/properties
POST   /wiki/api/v2/comments/{id}/properties
GET    /wiki/api/v2/content-properties/{id}
PUT    /wiki/api/v2/content-properties/{id}
DELETE /wiki/api/v2/content-properties/{id}
```

JSON key-value storage (max 32KB per property). Scope: `read:content-details:confluence`, `write:content-details:confluence`.

### Space Properties

```
GET    /wiki/api/v2/spaces/{id}/properties
POST   /wiki/api/v2/spaces/{id}/properties
GET    /wiki/api/v2/space-properties/{id}
PUT    /wiki/api/v2/space-properties/{id}
DELETE /wiki/api/v2/space-properties/{id}
```

Similar to content properties but scoped to spaces. Scope: `read:space:confluence`, `write:space:confluence`.

### Versions

```
GET /wiki/api/v2/pages/{id}/versions
GET /wiki/api/v2/blogposts/{id}/versions
GET /wiki/api/v2/custom-content/{id}/versions
GET /wiki/api/v2/attachments/{id}/versions
```

### Tasks

```
GET /wiki/api/v2/tasks
GET /wiki/api/v2/tasks/{id}
```

Returns inline tasks from page content. Scope: `read:page:confluence`.

### Likes

```
GET /wiki/api/v2/pages/{id}/likes
GET /wiki/api/v2/blogposts/{id}/likes
GET /wiki/api/v2/footer-comments/{id}/likes
GET /wiki/api/v2/inline-comments/{id}/likes
```

### Operations

```
GET /wiki/api/v2/pages/{id}/operations
GET /wiki/api/v2/blogposts/{id}/operations
GET /wiki/api/v2/spaces/{id}/operations
GET /wiki/api/v2/attachments/{id}/operations
GET /wiki/api/v2/custom-content/{id}/operations
```

Returns list of permitted operations (read, update, delete, etc.) for the authenticated user on the specified entity.

### Space Permissions

```
GET /wiki/api/v2/spaces/{id}/permissions
```

Returns all permissions for a space. Valid operations: `create` (page, blogpost, comment, attachment), `read` (space), `delete` (page, blogpost, comment, attachment, space), `export` (space), `administer` (space), `archive` (page), `restrict_content` (space).

### Space Roles

```
GET    /wiki/api/v2/spaces/{id}/roles
POST   /wiki/api/v2/spaces/{id}/roles
PUT    /wiki/api/v2/spaces/{id}/roles/{roleId}
DELETE /wiki/api/v2/spaces/{id}/roles/{roleId}
```

Manage custom roles with specific space permission sets.

### Whiteboards

```
POST   /wiki/api/v2/whiteboards
GET    /wiki/api/v2/whiteboards/{id}
DELETE /wiki/api/v2/whiteboards/{id}
```

**Create whiteboard request body:**

```json
{
  "spaceId": "SPACE_ID",
  "title": "Whiteboard Title",
  "parentId": "PARENT_PAGE_ID",
  "templateKey": "optional-template",
  "locale": "en-US"
}
```

**Response includes:** `id`, `type`, `status`, `title`, `parentId`, `parentType`, `position`, `authorId`, `ownerId`, `createdAt`, `spaceId`, `version`.

Scope: `read:whiteboard:confluence`, `write:whiteboard:confluence`, `delete:whiteboard:confluence`.

### Databases

```
POST   /wiki/api/v2/databases
GET    /wiki/api/v2/databases/{id}
DELETE /wiki/api/v2/databases/{id}
```

Confluence databases (structured data tables). Create requires permission to view the space and create a database in it.

Scope: `read:database:confluence`, `write:database:confluence`, `delete:database:confluence`.

### Folders

```
GET    /wiki/api/v2/folders
GET    /wiki/api/v2/folders/{id}
POST   /wiki/api/v2/folders
DELETE /wiki/api/v2/folders/{id}
```

**Query parameters for list:**

| Parameter | Type   | Description                      |
| --------- | ------ | -------------------------------- |
| `sort`    | string | Sort order                       |
| `cursor`  | string | Pagination cursor                |
| `status`  | string | `current`, `archived`, `trashed` |
| `limit`   | int    | 1-250 (default 50)               |

**Get by ID parameters:** `include-labels`, `include-properties`, `include-operations`, `include-versions`.

Scope: `read:space:confluence`, `write:space:confluence`.

### Smart Links

```
POST   /wiki/api/v2/smart-links
GET    /wiki/api/v2/smart-links/{id}
DELETE /wiki/api/v2/smart-links/{id}
```

Smart Links are URL cards embedded in the content tree (not inline links within page content). They appear alongside pages, whiteboards, databases in the space sidebar.

Scope: `read:smartlink:confluence`, `write:smartlink:confluence`, `delete:smartlink:confluence`.

### Custom Content

```
GET    /wiki/api/v2/custom-content
POST   /wiki/api/v2/custom-content
GET    /wiki/api/v2/custom-content/{id}
PUT    /wiki/api/v2/custom-content/{id}
DELETE /wiki/api/v2/custom-content/{id}
GET    /wiki/api/v2/pages/{id}/custom-content
GET    /wiki/api/v2/blogposts/{id}/custom-content
GET    /wiki/api/v2/spaces/{id}/custom-content
```

Extensible content types created by apps (e.g., decision logs, retrospectives).

### Classification Level

```
GET    /wiki/api/v2/classification-levels
GET    /wiki/api/v2/spaces/{id}/classification-level
GET    /wiki/api/v2/pages/{id}/classification-level
PUT    /wiki/api/v2/pages/{id}/classification-level
DELETE /wiki/api/v2/pages/{id}/classification-level
GET    /wiki/api/v2/blogposts/{id}/classification-level
PUT    /wiki/api/v2/blogposts/{id}/classification-level
DELETE /wiki/api/v2/blogposts/{id}/classification-level
```

Data classification labels defined by organization (e.g., Public, Internal, Confidential, Restricted). `DELETE` resets to space default classification.

Scope: `read:page:confluence` (read), `write:page:confluence` (update), `manage:confluence-configuration` (manage levels).

### Data Policies

```
GET /wiki/api/v2/data-policies
GET /wiki/api/v2/data-policies/spaces
```

Data governance metadata. Returns policy info and affected spaces. **Only available to apps** (not personal API tokens).

Scope: `read:confluence-data-policy:confluence`.

### Redactions

```
POST /wiki/api/v2/pages/{id}/redactions
POST /wiki/api/v2/blogposts/{id}/redactions
```

Redact (permanently remove) content from specific page/blog versions. Uses `versionNumber` field. Note: `cleanHistory` field deprecated June 30, 2026.

Scope: `write:page:confluence`, `manage:confluence-configuration`.

### User

```
GET /wiki/api/v2/users/{id}
GET /wiki/api/v2/users/bulk
```

**Bulk user lookup parameters:**

| Parameter    | Type     | Description         |
| ------------ | -------- | ------------------- |
| `accountIds` | string[] | List of account IDs |

Scope: `read:confluence-user:confluence`.

**V1 user endpoints (still widely used):**

```
GET /wiki/rest/api/user/current
GET /wiki/rest/api/user?accountId={id}
GET /wiki/rest/api/user/bulk?accountId={id1}&accountId={id2}
GET /wiki/rest/api/user/memberof?accountId={id}
```

### App Properties

```
GET    /wiki/api/v2/app/properties
GET    /wiki/api/v2/app/properties/{key}
POST   /wiki/api/v2/app/properties/{key}
PUT    /wiki/api/v2/app/properties/{key}
DELETE /wiki/api/v2/app/properties/{key}
```

App-level key-value storage for Connect/Forge apps. Not available via personal API tokens.

### Admin Key

```
GET    /wiki/api/v2/admin-key
POST   /wiki/api/v2/admin-key
DELETE /wiki/api/v2/admin-key
```

Premium/Enterprise feature. Enables bypassing access restrictions with `Atl-Confluence-With-Admin-Key: true` header.

---

## Pagination

### V1 — Offset-Based

```json
{
  "results": [...],
  "start": 0,
  "limit": 25,
  "size": 25,
  "_links": {
    "next": "/rest/api/content?start=25&limit=25"
  }
}
```

**Loop pattern:**

```bash
CONFLUENCE_AUTH=$(echo -n "email@domain.com:API_TOKEN" | base64)
START=0
LIMIT=25
while true; do
  RESPONSE=$(curl -s -H "Authorization: Basic ${CONFLUENCE_AUTH}" \
    "https://domain.atlassian.net/wiki/rest/api/content?spaceKey=DEV&limit=$LIMIT&start=$START")
  SIZE=$(echo "$RESPONSE" | jq '.size')
  # process results...
  if [ "$SIZE" -lt "$LIMIT" ]; then break; fi
  START=$((START + LIMIT))
done
```

### V2 — Cursor-Based

```json
{
  "results": [...],
  "_links": {
    "next": "/wiki/api/v2/pages?cursor=OPAQUE_TOKEN&limit=25"
  }
}
```

**Loop pattern:**

```bash
CONFLUENCE_AUTH=$(echo -n "email@domain.com:API_TOKEN" | base64)
URL="https://domain.atlassian.net/wiki/api/v2/spaces/12345/pages?limit=25"
while [ -n "$URL" ]; do
  RESPONSE=$(curl -s -H "Authorization: Basic ${CONFLUENCE_AUTH}" "$URL")
  # process results...
  URL=$(echo "$RESPONSE" | jq -r '._links.next // empty')
  if [ -n "$URL" ]; then
    URL="https://domain.atlassian.net${URL}"
  fi
done
```

---

## Rate Limits (2026)

### Point-Based System (enforcement from March 2, 2026)

| Operation          | Points                             |
| ------------------ | ---------------------------------- |
| Read request       | 1 point                            |
| Write request      | 1 point + 1 per object             |
| Identity operation | 2 points                           |
| Bulk operations    | 1 point + 1 per object in response |

**Response headers (beta):**

```
Beta-RateLimit-Policy: 100;w=60
Beta-RateLimit: limit=100, remaining=95, reset=45
```

**Best practices:**

- Use bulk endpoints where available
- Implement exponential backoff on 429 responses
- Cache responses when possible
- Use webhooks instead of polling

---

## Error Handling

| Status | Meaning      | Common Cause                   |
| ------ | ------------ | ------------------------------ |
| 200    | Success      | —                              |
| 201    | Created      | Content created                |
| 204    | No Content   | Delete successful              |
| 400    | Bad Request  | Invalid body, missing fields   |
| 401    | Unauthorized | Invalid/missing credentials    |
| 403    | Forbidden    | Insufficient permissions       |
| 404    | Not Found    | Invalid ID, no view permission |
| 409    | Conflict     | Version conflict on update     |
| 429    | Rate Limited | Too many requests              |

**Error response format:**

```json
{
  "statusCode": 400,
  "message": "Title is required",
  "data": {
    "authorized": true,
    "valid": false,
    "errors": [{ "message": { "key": "title.required" } }]
  }
}
```

**Version conflict resolution:**

```bash
CONFLUENCE_AUTH=$(echo -n "email@domain.com:API_TOKEN" | base64)

# 1. Get current version
VERSION=$(curl -s -H "Authorization: Basic ${CONFLUENCE_AUTH}" \
  "https://domain.atlassian.net/wiki/rest/api/content/12345?expand=version" \
  | jq '.version.number')

# 2. Update with incremented version
curl -s -X PUT \
  -H "Authorization: Basic ${CONFLUENCE_AUTH}" \
  -H "Content-Type: application/json" \
  -d "{\"id\":\"12345\",\"type\":\"page\",\"title\":\"Title\",\"version\":{\"number\":$((VERSION+1))},\"body\":{\"storage\":{\"value\":\"<p>New</p>\",\"representation\":\"storage\"}}}" \
  "https://domain.atlassian.net/wiki/rest/api/content/12345"
```

---

## Common Workflows

### Copy Page Content

```bash
CONFLUENCE_AUTH=$(echo -n "email@domain.com:API_TOKEN" | base64)

# 1. Get source page body
BODY=$(curl -s -H "Authorization: Basic ${CONFLUENCE_AUTH}" \
  "https://domain.atlassian.net/wiki/rest/api/content/SOURCE_ID?expand=body.storage" \
  | jq -r '.body.storage.value')

# 2. Create new page with same body (use file-based approach for safety)
python3 -c "
import json
payload = {
    'type': 'page', 'title': 'Copy of Page',
    'space': {'key': 'DEV'},
    'body': {'storage': {'value': open('/dev/stdin').read(), 'representation': 'storage'}}
}
json.dump(payload, open('/tmp/copy-payload.json', 'w'))
" <<< "$BODY"

curl -s -X POST \
  -H "Authorization: Basic ${CONFLUENCE_AUTH}" \
  -H "Content-Type: application/json" \
  -d @/tmp/copy-payload.json \
  "https://domain.atlassian.net/wiki/rest/api/content"
```

### Bulk Update Labels

```bash
CONFLUENCE_AUTH=$(echo -n "email@domain.com:API_TOKEN" | base64)

# Find pages with old label, add new label
curl -s -H "Authorization: Basic ${CONFLUENCE_AUTH}" \
  "https://domain.atlassian.net/wiki/rest/api/search?cql=label=old-label&limit=100" \
  | jq -r '.results[].content.id' \
  | while read ID; do
    curl -s -X POST \
      -H "Authorization: Basic ${CONFLUENCE_AUTH}" \
      -H "Content-Type: application/json" \
      -d '[{"name":"new-label","prefix":"global"}]' \
      "https://domain.atlassian.net/wiki/rest/api/content/$ID/label"
  done
```

### Archive Pages in Space

```bash
# V1 — archive via status change
curl -s -X POST \
  -H "Authorization: Basic ${CONFLUENCE_AUTH}" \
  -H "Content-Type: application/json" \
  -d '{"pages":[{"id":"12345"},{"id":"67890"}]}' \
  'https://domain.atlassian.net/wiki/rest/api/content/archive'
```
