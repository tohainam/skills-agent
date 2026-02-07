# JQL (Jira Query Language) Complete Reference

## Query Structure

```
field OPERATOR value [KEYWORD field OPERATOR value]* [ORDER BY field [ASC|DESC]]
```

## Fields

### Standard Fields

| Field               | Aliases          | Type            | Example                          |
| ------------------- | ---------------- | --------------- | -------------------------------- |
| `project`           |                  | Project         | `project = "PROJ"`               |
| `issuetype`         | `type`           | Issue Type      | `issuetype = Bug`                |
| `status`            |                  | Status          | `status = "In Progress"`         |
| `statusCategory`    |                  | Category        | `statusCategory = "In Progress"` |
| `priority`          |                  | Priority        | `priority = High`                |
| `resolution`        |                  | Resolution      | `resolution = Unresolved`        |
| `assignee`          |                  | User            | `assignee = currentUser()`       |
| `reporter`          |                  | User            | `reporter = "john.doe"`          |
| `creator`           |                  | User            | `creator = "jane"`               |
| `created`           | `createdDate`    | Date            | `created >= -7d`                 |
| `updated`           | `updatedDate`    | Date            | `updated >= startOfDay()`        |
| `due`               | `dueDate`        | Date            | `due <= endOfWeek()`             |
| `resolved`          | `resolutionDate` | Date            | `resolved >= -1m`                |
| `labels`            | `label`          | Label           | `labels = "backend"`             |
| `component`         |                  | Component       | `component = "API"`              |
| `fixVersion`        |                  | Version         | `fixVersion = "2.0"`             |
| `affectedVersion`   |                  | Version         | `affectedVersion = "1.5"`        |
| `sprint`            |                  | Sprint          | `sprint IN openSprints()`        |
| `epic`              | `"Epic Link"`    | Epic            | `epic = PROJ-100`                |
| `parent`            |                  | Parent          | `parent = PROJ-50`               |
| `summary`           |                  | Text            | `summary ~ "login"`              |
| `description`       |                  | Text            | `description ~ "error"`          |
| `comment`           |                  | Text            | `comment ~ "workaround"`         |
| `text`              |                  | All text fields | `text ~ "timeout"`               |
| `environment`       |                  | Text            | `environment ~ "production"`     |
| `key`               | `id`, `issue`    | Issue Key       | `key = PROJ-123`                 |
| `voter`             |                  | User            | `voter = currentUser()`          |
| `watcher`           |                  | User            | `watcher = "admin"`              |
| `level`             |                  | Security Level  | `level = "Confidential"`         |
| `originalEstimate`  |                  | Duration        | `originalEstimate > 1h`          |
| `remainingEstimate` |                  | Duration        | `remainingEstimate > 0`          |
| `timeSpent`         |                  | Duration        | `timeSpent > 2h`                 |
| `workRatio`         |                  | Number          | `workRatio > 100`                |

### Custom Fields

```
-- By name (must be quoted if contains spaces):
"My Custom Field" = "value"
cf[10001] = "value"           -- by field ID
```

## Operators

### Comparison Operators

| Operator | Description      | Example             |
| -------- | ---------------- | ------------------- |
| `=`      | Equals           | `status = Open`     |
| `!=`     | Not equals       | `status != Done`    |
| `>`      | Greater than     | `priority > Medium` |
| `>=`     | Greater or equal | `created >= -7d`    |
| `<`      | Less than        | `due < now()`       |
| `<=`     | Less or equal    | `updated <= -30d`   |

### String/Text Operators

| Operator | Description            | Example                   |
| -------- | ---------------------- | ------------------------- |
| `~`      | Contains (text search) | `summary ~ "login error"` |
| `!~`     | Does not contain       | `summary !~ "test"`       |

**Text search supports:**

- Exact phrase: `summary ~ "\"exact phrase\""` (escaped quotes)
- Wildcard: `summary ~ "log*"` (prefix match)
- Single char wildcard: `summary ~ "te?t"`
- Fuzzy: `summary ~ "roam~"` (similar words)
- Proximity: `summary ~ "\"login error\"~5"` (within 5 words)
- Boolean: `summary ~ "login AND error"`, `summary ~ "login OR signup"`

### Set Operators

| Operator | Description | Example                          |
| -------- | ----------- | -------------------------------- |
| `IN`     | In set      | `status IN ("Open", "Reopened")` |
| `NOT IN` | Not in set  | `priority NOT IN (Low, Lowest)`  |

### Null Operators

| Operator       | Description       | Example                  |
| -------------- | ----------------- | ------------------------ |
| `IS EMPTY`     | No value          | `assignee IS EMPTY`      |
| `IS NOT EMPTY` | Has value         | `due IS NOT EMPTY`       |
| `IS NULL`      | Same as EMPTY     | `assignee IS NULL`       |
| `IS NOT NULL`  | Same as NOT EMPTY | `fixVersion IS NOT NULL` |

### History Operators

**Only supported for:** assignee, priority, fixVersion, reporter, resolution, status

| Operator     | Description          | Example                              |
| ------------ | -------------------- | ------------------------------------ |
| `WAS`        | Was ever this value  | `status WAS "In Progress"`           |
| `WAS NOT`    | Was never this value | `status WAS NOT "Done"`              |
| `WAS IN`     | Was ever in set      | `status WAS IN ("Open", "Reopened")` |
| `WAS NOT IN` | Was never in set     | `priority WAS NOT IN (Low, Lowest)`  |
| `CHANGED`    | Value changed        | `status CHANGED`                     |

**History predicates (used with WAS/CHANGED):**

| Predicate                 | Example                                                 |
| ------------------------- | ------------------------------------------------------- |
| `AFTER "date"`            | `status WAS "Open" AFTER "2025/01/01"`                  |
| `BEFORE "date"`           | `status WAS "Open" BEFORE "2025/06/01"`                 |
| `DURING ("start", "end")` | `status WAS "Open" DURING ("2025/01/01", "2025/06/01")` |
| `ON "date"`               | `status WAS "Open" ON "2025/03/15"`                     |
| `BY "user"`               | `status CHANGED BY "john"`                              |
| `FROM "value"`            | `status CHANGED FROM "Open"`                            |
| `TO "value"`              | `status CHANGED TO "Done"`                              |

**Combined example:**

```
status CHANGED FROM "Open" TO "In Progress" BY "john" AFTER -7d
```

## Keywords

| Keyword    | Description           | Example                                  |
| ---------- | --------------------- | ---------------------------------------- |
| `AND`      | Both conditions true  | `project = A AND status = Open`          |
| `OR`       | Either condition true | `priority = High OR priority = Critical` |
| `NOT`      | Negate condition      | `NOT status = Done`                      |
| `ORDER BY` | Sort results          | `ORDER BY created DESC`                  |
| `ASC`      | Ascending sort        | `ORDER BY priority ASC`                  |
| `DESC`     | Descending sort       | `ORDER BY updated DESC`                  |
| `EMPTY`    | No value (with IS)    | `assignee IS EMPTY`                      |
| `NULL`     | Same as EMPTY         | `fixVersion IS NULL`                     |

**Multi-field ORDER BY:** `ORDER BY priority DESC, created ASC`

## Functions - Complete List

### User Functions

| Function                 | Returns                | Example                               |
| ------------------------ | ---------------------- | ------------------------------------- |
| `currentUser()`          | Current user           | `assignee = currentUser()`            |
| `membersOf("group")`     | Group members          | `assignee IN membersOf("developers")` |
| `componentsLeadByUser()` | Components led by user | `component IN componentsLeadByUser()` |

### Date/Time Functions

All date functions accept optional offset parameter: `startOfDay(-1)` = yesterday start.

| Function               | Returns            | Example                       |
| ---------------------- | ------------------ | ----------------------------- |
| `now()`                | Current datetime   | `due < now()`                 |
| `currentLogin()`       | Current login time | `created > currentLogin()`    |
| `lastLogin()`          | Last login time    | `updated > lastLogin()`       |
| `startOfDay(offset)`   | Day start          | `created >= startOfDay(-1)`   |
| `endOfDay(offset)`     | Day end            | `due <= endOfDay()`           |
| `startOfWeek(offset)`  | Week start         | `created >= startOfWeek()`    |
| `endOfWeek(offset)`    | Week end           | `due <= endOfWeek()`          |
| `startOfMonth(offset)` | Month start        | `created >= startOfMonth(-1)` |
| `endOfMonth(offset)`   | Month end          | `due <= endOfMonth()`         |
| `startOfYear(offset)`  | Year start         | `created >= startOfYear()`    |
| `endOfYear(offset)`    | Year end           | `due <= endOfYear()`          |

### Sprint Functions

| Function          | Returns        | Example                     |
| ----------------- | -------------- | --------------------------- |
| `openSprints()`   | Active sprints | `sprint IN openSprints()`   |
| `closedSprints()` | Closed sprints | `sprint IN closedSprints()` |
| `futureSprints()` | Future sprints | `sprint IN futureSprints()` |

### Issue Functions

| Function                      | Returns                | Example                           |
| ----------------------------- | ---------------------- | --------------------------------- |
| `linkedIssues(key, linkType)` | Linked issues          | `issue IN linkedIssues("PROJ-1")` |
| `votedIssues()`               | Issues voted by user   | `issue IN votedIssues()`          |
| `watchedIssues()`             | Issues watched by user | `issue IN watchedIssues()`        |
| `updatedBy("user", "date")`   | Issues updated by user | `issue IN updatedBy("admin")`     |

### Version Functions

| Function                             | Returns                  | Example                                          |
| ------------------------------------ | ------------------------ | ------------------------------------------------ |
| `earliestUnreleasedVersion(project)` | First unreleased version | `fixVersion = earliestUnreleasedVersion("PROJ")` |
| `latestReleasedVersion(project)`     | Last released version    | `fixVersion = latestReleasedVersion("PROJ")`     |
| `releasedVersions(project)`          | All released versions    | `fixVersion IN releasedVersions()`               |
| `unreleasedVersions(project)`        | All unreleased versions  | `fixVersion IN unreleasedVersions()`             |

## Date Formats

```
-- Absolute dates (quotes required):
created >= "2025-01-15"
created >= "2025/01/15"
created >= "2025-01-15 09:30"

-- Relative dates (no quotes):
created >= -7d              -- 7 days ago
created >= -2w              -- 2 weeks ago
created >= -3m              -- 3 months ago
created >= -1y              -- 1 year ago
updated >= -4h              -- 4 hours ago
-- Units: y(year) M(month) w(week) d(day) h(hour) m(minute)
-- Compound: created >= -4w 2d  (4 weeks and 2 days ago)

-- Function-based:
created >= startOfDay()     -- today midnight
created >= startOfWeek(-1)  -- last week start
created >= startOfMonth()   -- this month start
```

## Reserved Characters & Escaping

**Reserved JQL characters:** `space + . , ; ? | * / % ^ $ # @ [ ]`

```
-- Quote values with spaces:
project = "My Project"

-- Either single or double quotes:
project = 'My Project'

-- Escape quotes in text search:
summary ~ "test \"quoted\" value"

-- Text search reserved chars need double backslash:
summary ~ "C\\+\\+"
```

## Saved Filter References

```
-- Use saved filter by name:
filter = "My Open Issues"

-- Combine filters:
filter = "High Priority" AND assignee = currentUser()

-- Combine multiple filters:
(filter = "Urgent" OR filter = "Blockers") AND updated >= -7d
```

## Text Search Advanced Syntax

The `~` operator supports boolean and wildcard syntax inside text values:

```
-- Boolean (must be ALL CAPS inside text):
summary ~ "login AND error"
summary ~ "bug OR defect"
summary ~ "error NOT timeout"

-- Require term with +:
summary ~ "+critical error"

-- Exclude term with -:
summary ~ "error -timeout"

-- Wildcard:
summary ~ "log*"            -- prefix match
summary ~ "te?t"            -- single char wildcard

-- Fuzzy (find similar words):
summary ~ "roam~"           -- matches foam, roams

-- Proximity (words within N words of each other):
summary ~ "\"login error\"~5"
```

## New in 2025-2026

- **AI-powered JQL error fixing** - auto-detects and suggests fixes for syntax errors, typos
- **JQL consistency (Jan 2026)** - consistent EMPTY/!= behavior across all Jira Cloud features
- **Max clause count (11.3.2+)** - Jira limits overly complex queries to prevent OOM
- **Performance suggestions** - Jira shows "Edit filter to improve performance" for queries missing `project` clause
- **Terminology transition** - "issue" → "work item", "project" → "space" (old keywords still work)
- **Enhanced Calendar JQL** - filter by services, Assets objects, change types, custom fields

## Performance Best Practices

1. **Always include `project`** - narrows search scope significantly
2. **Use indexed fields first** - `project`, `issuetype`, `status`, `assignee`
3. **Avoid negations** - `!=`, `NOT`, `!~` are slower than positive matches
4. **Limit text searches** - `text ~ "word"` searches all text fields (slow). Prefer `summary ~ "word"`
5. **Use `IN` over `OR`** - `status IN ("A", "B")` is faster than `status = "A" OR status = "B"`
6. **Limit date ranges** - `created >= -30d` is faster than unbounded `created >= "2020-01-01"`
7. **statusCategory over status** - `statusCategory = "In Progress"` matches across projects without naming each status
8. **Use saved filters** - `filter = "MyFilter"` for reusable complex queries

## Practical Query Examples

```
-- My open issues, newest first
assignee = currentUser() AND resolution = Unresolved ORDER BY created DESC

-- Team's overdue bugs
project = PROJ AND issuetype = Bug AND due < now() AND resolution = Unresolved

-- Issues updated this week
project = PROJ AND updated >= startOfWeek()

-- Unassigned high-priority issues
priority IN (High, Highest) AND assignee IS EMPTY AND resolution = Unresolved

-- Issues that were reopened
status WAS "Resolved" AND status = "Open"

-- Sprint burndown: items done this sprint
sprint IN openSprints() AND status = Done

-- Recent status changes
status CHANGED AFTER -1w ORDER BY updated DESC

-- Issues without fix version for upcoming release
project = PROJ AND fixVersion IS EMPTY AND resolution = Unresolved

-- Cross-project search
project IN (PROJ1, PROJ2, PROJ3) AND statusCategory != Done

-- Custom field search
"Story Points" > 5 AND sprint IN openSprints()

-- Issues blocking others
issue IN linkedIssues("PROJ-100", "is blocked by")

-- Issues created by team but unresolved
reporter IN membersOf("dev-team") AND resolution = Unresolved
```
