# CQL — Confluence Query Language Reference

## Overview

CQL (Confluence Query Language) is the query language for searching Confluence content via REST API. Used with:

```
GET /wiki/rest/api/search?cql={URL_ENCODED_CQL}
GET /wiki/rest/api/content/search?cql={URL_ENCODED_CQL}
```

A CQL query consists of **clauses** connected by **keywords**.

**Clause structure:** `field operator value`

```
type = page AND space = "DEV" AND title ~ "API Guide"
```

---

## Fields

### Content Fields

| Field            | Operators                 | Description                       | Example                   |
| ---------------- | ------------------------- | --------------------------------- | ------------------------- |
| `type`           | `=`, `!=`, `IN`, `NOT IN` | Content type                      | `type = page`             |
| `id` / `content` | `=`, `!=`, `IN`, `NOT IN` | Content ID                        | `id = 12345`              |
| `title`          | `=`, `!=`, `~`, `!~`      | Page/blog title                   | `title ~ "API"`           |
| `text`           | `~`, `!~`                 | Full-text (title + body + labels) | `text ~ "error handling"` |
| `space`          | `=`, `!=`, `IN`, `NOT IN` | Space key                         | `space = DEV`             |
| `parent`         | `=`, `!=`                 | Direct parent ID                  | `parent = 12345`          |
| `ancestor`       | `=`, `!=`                 | Any ancestor ID                   | `ancestor = 12345`        |

**Content type values:** `page`, `blogpost`, `comment`, `attachment`, `whiteboard`, `database`, `embed`, `folder`

### User Fields

| Field                    | Operators                 | Description          | Example                     |
| ------------------------ | ------------------------- | -------------------- | --------------------------- |
| `creator`                | `=`, `!=`, `IN`, `NOT IN` | Content creator      | `creator = currentUser()`   |
| `contributor`            | `=`, `!=`                 | Created or edited by | `contributor = "user-id"`   |
| `mention`                | `=`, `!=`                 | Mentioned in content | `mention = currentUser()`   |
| `watcher`                | `=`, `!=`                 | Watching content     | `watcher = currentUser()`   |
| `favourite` / `favorite` | `=`, `!=`                 | Favorited by         | `favourite = currentUser()` |

**User identifiers:** Use account ID (e.g., `"5b10ac8d82e05b22cc7d4ef5"`) or `currentUser()` function.

### Date Fields

| Field          | Operators                       | Description        | Example                        |
| -------------- | ------------------------------- | ------------------ | ------------------------------ |
| `created`      | `=`, `!=`, `>`, `>=`, `<`, `<=` | Creation date      | `created > "2025-01-01"`       |
| `lastmodified` | `=`, `!=`, `>`, `>=`, `<`, `<=` | Last modified date | `lastmodified > startOfWeek()` |

**Date format:** `"YYYY-MM-DD"` or `"YYYY/MM/DD"` or use date functions.

### Metadata Fields

| Field   | Operators                 | Description    | Example               |
| ------- | ------------------------- | -------------- | --------------------- |
| `label` | `=`, `!=`, `IN`, `NOT IN` | Content label  | `label = "important"` |
| `macro` | `=`, `!=`                 | Contains macro | `macro = jira`        |

---

## Operators

### Comparison Operators

| Operator | Name                | Usage          | Example                          |
| -------- | ------------------- | -------------- | -------------------------------- |
| `=`      | EQUALS              | Exact match    | `space = "DEV"`                  |
| `!=`     | NOT EQUALS          | Not equal      | `type != blogpost`               |
| `>`      | GREATER THAN        | After (dates)  | `created > "2025-01-01"`         |
| `>=`     | GREATER THAN EQUALS | On or after    | `lastmodified >= startOfMonth()` |
| `<`      | LESS THAN           | Before (dates) | `created < "2025-06-01"`         |
| `<=`     | LESS THAN EQUALS    | On or before   | `lastmodified <= endOfDay()`     |

### Text Operators

| Operator | Name             | Usage                  | Example                |
| -------- | ---------------- | ---------------------- | ---------------------- |
| `~`      | CONTAINS         | Fuzzy/exact text match | `title ~ "API Guide"`  |
| `!~`     | DOES NOT CONTAIN | Text exclusion         | `text !~ "deprecated"` |

**`~` operator supports:**

- Exact phrase: `title ~ "exact phrase"`
- Single word: `title ~ keyword`
- Wildcards: `title ~ "API*"` (prefix), `title ~ "*guide"` (suffix)

### Set Operators

| Operator | Name   | Usage              | Example                             |
| -------- | ------ | ------------------ | ----------------------------------- |
| `IN`     | IN     | Match any in list  | `space IN ("DEV", "QA", "PROD")`    |
| `NOT IN` | NOT IN | Match none in list | `type NOT IN (comment, attachment)` |

---

## Keywords

| Keyword    | Usage                      | Example                       |
| ---------- | -------------------------- | ----------------------------- |
| `AND`      | Both conditions must match | `type = page AND space = DEV` |
| `OR`       | Either condition matches   | `space = DEV OR space = QA`   |
| `NOT`      | Negate condition           | `NOT type = comment`          |
| `ORDER BY` | Sort results               | `ORDER BY lastmodified DESC`  |

**Operator precedence:** `NOT` > `AND` > `OR`

**Use parentheses for complex logic:**

```
(type = page AND space = DEV) OR (type = blogpost AND creator = currentUser())
```

**ORDER BY directions:** `ASC` (ascending, default), `DESC` (descending)

**Sortable fields:** `created`, `lastmodified`, `title`, `type`

---

## Functions

### Date Functions

| Function         | Description            | Example                        |
| ---------------- | ---------------------- | ------------------------------ |
| `now()`          | Current timestamp      | `lastmodified > now("-7d")`    |
| `startOfDay()`   | Start of today         | `created > startOfDay()`       |
| `endOfDay()`     | End of today           | `created < endOfDay()`         |
| `startOfWeek()`  | Start of current week  | `lastmodified > startOfWeek()` |
| `endOfWeek()`    | End of current week    | `created < endOfWeek()`        |
| `startOfMonth()` | Start of current month | `created > startOfMonth()`     |
| `endOfMonth()`   | End of current month   | `created < endOfMonth()`       |
| `startOfYear()`  | Start of current year  | `created > startOfYear()`      |
| `endOfYear()`    | End of current year    | `created < endOfYear()`        |

**Offset syntax:** Functions accept offset strings:

```
now("-4w")           # 4 weeks ago
now("-30d")          # 30 days ago
now("-2h")           # 2 hours ago
startOfDay("-1d")    # Start of yesterday
startOfMonth("-3M")  # Start of 3 months ago
startOfYear("-1y")   # Start of last year
```

**Offset units:** `y` (year), `M` (month), `w` (week), `d` (day), `h` (hour), `m` (minute)

### User Functions

| Function        | Description    | Example                   |
| --------------- | -------------- | ------------------------- |
| `currentUser()` | Logged-in user | `creator = currentUser()` |

---

## Example Queries

### By Content Type

```
# All pages in a space
type = page AND space = "DEV"

# All blog posts
type = blogpost

# All attachments in a space
type = attachment AND space = "DOCS"
```

### By Text / Title

```
# Exact title match
title = "Release Notes v2.0"

# Title contains
title ~ "API"

# Full-text search
text ~ "error handling best practices"

# Title starts with
title ~ "Release*"
```

### By User

```
# Created by current user
creator = currentUser()

# Modified by specific user
contributor = "5b10ac8d82e05b22cc7d4ef5"

# Watching
watcher = currentUser()

# Mentioning current user
mention = currentUser()

# Favorited
favourite = currentUser()
```

### By Date

```
# Created today
created > startOfDay()

# Modified this week
lastmodified > startOfWeek()

# Created in last 30 days
created > now("-30d")

# Created in 2025
created > "2025-01-01" AND created < "2026-01-01"

# Not modified in 6 months
lastmodified < now("-6M")

# Created last month
created > startOfMonth("-1M") AND created < startOfMonth()
```

### By Label

```
# Single label
label = "important"

# Multiple labels (OR)
label IN ("important", "urgent", "critical")

# Pages with specific label in specific space
type = page AND space = DEV AND label = "api-docs"
```

### By Macro

```
# Pages containing JIRA macro
macro = jira

# Pages containing code macro
macro = code
```

### Complex Queries

```
# Active project docs modified recently
type = page AND space = "PROJECT" AND label = "active" AND lastmodified > now("-7d") ORDER BY lastmodified DESC

# All content by current user across spaces
contributor = currentUser() AND type IN (page, blogpost) ORDER BY created DESC

# Stale documentation (not updated in 1 year)
type = page AND space IN ("DOCS", "API") AND lastmodified < now("-1y") ORDER BY lastmodified ASC

# Search with parent context
type = page AND ancestor = 12345 AND label = "reviewed"

# Pages without a specific label (workaround: search all, exclude in code)
type = page AND space = "DEV" AND label != "archived"
```

### Using in REST API

```bash
# Setup auth (see api-reference.md for details)
CONFLUENCE_AUTH=$(echo -n "email@domain.com:API_TOKEN" | base64)

# URL-encode the CQL query
curl -s -H "Authorization: Basic ${CONFLUENCE_AUTH}" \
  "https://domain.atlassian.net/wiki/rest/api/search?cql=type%3Dpage%20AND%20space%3DDEV&limit=50&expand=content.body.storage"

# With context
curl -s -H "Authorization: Basic ${CONFLUENCE_AUTH}" \
  'https://domain.atlassian.net/wiki/rest/api/search?cql=type=page&cqlcontext={"spaceKey":"DEV"}'

# Using content/search endpoint
curl -s -H "Authorization: Basic ${CONFLUENCE_AUTH}" \
  "https://domain.atlassian.net/wiki/rest/api/content/search?cql=label=important&expand=space,version"
```

---

## Limitations

- Cannot compare two fields (e.g., `created > lastmodified` is NOT valid)
- `text ~` performs full-text search, not regex
- CQL is used via V1 search endpoints; V2 does not have its own CQL endpoint
- Maximum CQL query length varies by instance
- `OR` between different fields may have performance impact on large instances
- Nested `NOT` expressions may behave unexpectedly — use `!=` or `NOT IN` instead
