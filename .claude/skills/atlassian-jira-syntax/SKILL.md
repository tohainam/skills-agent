---
name: atlassian-jira-syntax
description: PROACTIVE — Use before writing any Jira issue description, comment, or JQL query to ensure correct syntax. Use when formatting text in Jira wiki markup or Markdown, creating tables, panels, code blocks, or info/warning panels in Jira. Use when building JQL filters, dashboards, or automation rules with smart values. Use when converting content between Markdown and Jira wiki markup, or when encountering Jira text formatting errors. Use when searching issues via JQL with operators like WAS, CHANGED, IN, or date functions like startOfWeek(), currentUser().
---

# Jira Syntax Reference

## Overview

Complete reference for Jira text formatting (wiki markup) and JQL (Jira Query Language). Covers both Jira Cloud and Data Center.

**Core principle:** Jira Cloud uses a rich-text editor with Markdown support + slash commands. Jira Data Center/Server uses wiki markup notation. JQL syntax is shared across both platforms.

## When to Use

- Writing/editing Jira issue descriptions or comments
- Building JQL queries for filters, dashboards, or API calls
- Formatting text with headings, tables, panels, code blocks
- Using Jira automation smart values
- Converting content between Markdown and Jira wiki markup

## Quick Reference - Text Formatting

| Format            | Wiki Markup (DC/Server)  | Markdown (Cloud)         |
| ----------------- | ------------------------ | ------------------------ |
| **Bold**          | `*bold*`                 | `**bold**`               |
| _Italic_          | `_italic_`               | `*italic*`               |
| ~~Strikethrough~~ | `-strikethrough-`        | `~~strikethrough~~`      |
| Underline         | `+underline+`            | N/A                      |
| Monospace         | `{{monospace}}`          | `` `monospace` ``        |
| Superscript       | `^superscript^`          | N/A                      |
| Subscript         | `~subscript~`            | N/A                      |
| Color             | `{color:red}text{color}` | N/A                      |
| Citation          | `??citation??`           | N/A                      |
| Heading           | `h1. Heading` ... `h6.`  | `# Heading` ... `######` |
| Blockquote        | `bq. quote`              | `> quote`                |
| Horizontal rule   | `----`                   | `---`                    |
| Line break        | `\\`                     | (double space or `\`)    |
| Link              | `[title\|url]`           | `[title](url)`           |
| Image             | `!image.png!`            | `![alt](url)`            |
| Mention           | `[~username]`            | `@username`              |

## Quick Reference - Lists

```
Wiki Markup:              Markdown (Cloud):
* item 1                  - item 1
** nested                   - nested
* item 2                  - item 2
# ordered 1               1. ordered 1
## nested ordered          1. nested ordered
# ordered 2               2. ordered 2
```

## Quick Reference - Tables

```
Wiki Markup:
||Header 1||Header 2||Header 3||
|Cell 1|Cell 2|Cell 3|
|Cell 4|Cell 5|Cell 6|

Markdown (Cloud):
| Header 1 | Header 2 | Header 3 |
|----------|----------|----------|
| Cell 1   | Cell 2   | Cell 3   |
```

## Quick Reference - Code & Panels

```
Wiki Markup:
{code:java}
public class Foo {}
{code}

{code:title=Example|language=javascript}
console.log("hello");
{code}

{noformat}
preformatted text, no syntax highlighting
{noformat}

{panel:title=My Panel|borderStyle=solid|bgColor=#EAE6FF}
Panel content here
{panel}

{info}Info panel content{info}
{warning}Warning content{warning}
{note}Note content{note}
{tip}Tip content{tip}
```

## Quick Reference - JQL

| Component       | Syntax                   | Example                                  |
| --------------- | ------------------------ | ---------------------------------------- |
| **Basic query** | `field operator value`   | `status = "In Progress"`                 |
| **AND**         | Combine (all must match) | `project = ABC AND status = Open`        |
| **OR**          | Either matches           | `priority = High OR priority = Critical` |
| **NOT**         | Negate                   | `NOT status = Done`                      |
| **ORDER BY**    | Sort results             | `ORDER BY created DESC`                  |
| **IN**          | Multiple values          | `status IN ("Open", "In Progress")`      |
| **IS EMPTY**    | No value                 | `assignee IS EMPTY`                      |
| **Contains**    | Text search              | `summary ~ "login bug"`                  |
| **WAS**         | Historical value         | `status WAS "In Progress"`               |
| **CHANGED**     | Value changed            | `status CHANGED FROM "Open" TO "Done"`   |

### Essential JQL Functions

| Function             | Purpose          | Example                             |
| -------------------- | ---------------- | ----------------------------------- |
| `currentUser()`      | Logged-in user   | `assignee = currentUser()`          |
| `membersOf("group")` | Group members    | `assignee IN membersOf("dev-team")` |
| `now()`              | Current time     | `due < now()`                       |
| `startOfDay()`       | Start of today   | `created >= startOfDay()`           |
| `endOfDay()`         | End of today     | `due <= endOfDay()`                 |
| `startOfWeek()`      | Start of week    | `created >= startOfWeek()`          |
| `endOfMonth()`       | End of month     | `due <= endOfMonth()`               |
| `startOfYear()`      | Start of year    | `created >= startOfYear(-1)`        |
| `openSprints()`      | Active sprints   | `sprint IN openSprints()`           |
| `closedSprints()`    | Closed sprints   | `sprint IN closedSprints()`         |
| `futureSprints()`    | Future sprints   | `sprint IN futureSprints()`         |
| `linkedIssues()`     | Linked issues    | `issue IN linkedIssues("PROJ-123")` |
| `votedIssues()`      | Issues you voted | `issue IN votedIssues()`            |
| `watchedIssues()`    | Issues you watch | `issue IN watchedIssues()`          |
| `updatedBy("user")`  | Updated by user  | `issue IN updatedBy("admin")`       |

### Operator Precedence

AND binds tighter than OR. Always use parentheses when mixing:

```
-- Correct: parentheses clarify intent
status = Open AND (priority = High OR priority = Critical)

-- Without parentheses, AND binds first:
status = Open AND priority = High OR priority = Critical
-- reads as: (status = Open AND priority = High) OR priority = Critical
```

### Relative Dates

Use `-Nd`, `-Nw`, `-Nm` for relative dates (negative = past):

```
created >= -7d           -- last 7 days
updated >= -2w           -- last 2 weeks
created >= -1m           -- last month
created >= startOfDay(-1) -- since yesterday start
```

### Reserved Characters

Characters requiring quoting: `space + . , ; ? | * / % ^ $ # @ [ ]`

- Use single or double quotes: `project = "My Project"`
- Escape quotes with backslash: `summary ~ "say \"hello\""`
- Text search special chars need `\\`: `summary ~ "test\\+case"`

See `jql-reference.md` for complete JQL fields, operators, functions, and advanced examples.
See `formatting-reference.md` for complete text formatting details and advanced markup.

## Common Mistakes

| Mistake                                         | Fix                                                                           |
| ----------------------------------------------- | ----------------------------------------------------------------------------- |
| Using Markdown in DC/Server fields              | Use wiki markup: `*bold*` not `**bold**`                                      |
| Using wiki markup in Cloud editor               | Use Markdown or WYSIWYG editor                                                |
| Missing quotes in JQL project names with spaces | `project = "My Project"` not `project = My Project`                           |
| Using `=` for text search                       | Use `~` for contains: `summary ~ "bug"`                                       |
| Forgetting AND precedence over OR               | Use parentheses: `(A OR B) AND C`                                             |
| `!=` for empty fields                           | Use `IS EMPTY` or `IS NOT EMPTY`                                              |
| WAS/CHANGED on unsupported fields               | Only works with: assignee, priority, fixVersion, reporter, resolution, status |
