---
name: atlassian-wiki-syntax
description: PROACTIVE — Use when creating, editing, or generating Confluence page content via wiki markup or storage format (XHTML). Use when working with Confluence REST API to create/update pages. Use when converting markdown/HTML to Confluence format. Use when building macros (info, code, panel, status, expand, toc). Use when encountering ac:structured-macro, ri:page, ac:link, ac:image, or other Confluence XML elements. Use when asked to write Confluence wiki content, format documentation for Confluence, or automate Confluence page generation.
---

# Confluence Wiki Syntax

## Overview

Confluence uses **two markup formats**: Wiki Markup (legacy input) and Storage Format (XHTML-based XML, the actual stored format). Wiki markup is converted to storage format on save. The REST API accepts both.

**Key distinction:** Wiki markup is for human typing in the editor. Storage format (XHTML) is what Confluence actually stores and what the REST API primarily uses.

## When to Use

- Creating Confluence pages via REST API
- Generating Confluence-compatible content programmatically
- Converting Markdown/HTML to Confluence format
- Editing page source via Storage Format Source Editor
- Building Confluence macros (info, code, panel, status, etc.)
- Working with `ac:structured-macro`, `ac:link`, `ac:image` elements

**Don't use for:**

- Confluence Cloud new editor (uses Atlassian Document Format / ADF, a JSON format)
- Simple WYSIWYG editing (use the visual editor instead)

## Quick Reference — Wiki Markup

| Element         | Syntax                               |
| --------------- | ------------------------------------ |
| Headings        | `h1.` through `h6.`                  |
| Bold            | `*text*`                             |
| Italic          | `_text_`                             |
| Underline       | `+text+`                             |
| Strikethrough   | `-text-`                             |
| Monospace       | `{{text}}`                           |
| Superscript     | `^text^`                             |
| Subscript       | `~text~`                             |
| Color           | `{color:red}text{color}`             |
| Bullet list     | `* item` (`** nested`)               |
| Numbered list   | `# item` (`## nested`)               |
| Table header    | `\|\|col1\|\|col2\|\|`               |
| Table cell      | `\|cell1\|cell2\|`                   |
| Link page       | `[Page Title]`                       |
| Link anchor     | `[#anchor]`                          |
| Link space      | `[SPACEKEY:Page Title]`              |
| Link external   | `[https://example.com]`              |
| Link alias      | `[display text\|Page Title]`         |
| User link       | `[~username]`                        |
| Image           | `!image.png!`                        |
| Image attrs     | `!image.png\|width=300,align=right!` |
| Horizontal rule | `----`                               |
| Line break      | `\\`                                 |
| Block quote     | `bq. text`                           |
| Citation        | `??text??`                           |

## Quick Reference — Macros (Wiki Markup)

```
{code:language=java|title=Example|linenumbers=true|collapse=false}
public class Hello { }
{code}

{info:title=Note|icon=true}Content here{info}
{note:title=Warning}Content{note}
{warning}Content{warning}
{tip}Content{tip}

{panel:title=My Panel|borderStyle=solid|borderColor=#ccc|bgColor=#f5f5f5}
Panel content
{panel}

{expand:Click to expand}Hidden content{expand}

{toc:maxLevel=3|style=square|type=list}

{anchor:my-anchor}

{noformat}Plain text, no formatting{noformat}

{excerpt:hidden=true}Reusable text{excerpt}

{include:SPACEKEY:Page Title}

{children:depth=2|sort=title|all=true}

{section:border=true}
{column:width=50%}Left{column}
{column:width=50%}Right{column}
{section}

{status:colour=Green|title=Done|subtle=true}
```

## Quick Reference — Storage Format (XHTML)

See storage-format-reference.md for complete XML examples.

**Core structure:**

```xml
<!-- Standard HTML elements work -->
<p>Paragraph</p>
<h1>Heading</h1>
<strong>Bold</strong> <em>Italic</em>
<ul><li>Bullet</li></ul>
<ol><li>Numbered</li></ol>
<table><tr><th>Header</th><td>Cell</td></tr></table>

<!-- Confluence-specific elements use ac: and ri: namespaces -->
<ac:structured-macro ac:name="macroName">
  <ac:parameter ac:name="paramName">value</ac:parameter>
  <ac:rich-text-body><p>Rich content</p></ac:rich-text-body>
</ac:structured-macro>
```

**Links:**

```xml
<ac:link>
  <ri:page ri:content-title="Page Title" ri:space-key="SPACEKEY" />
  <ac:link-body>Display Text</ac:link-body>
</ac:link>
```

**Images:**

```xml
<ac:image ac:align="center" ac:width="500">
  <ri:attachment ri:filename="image.png" />
</ac:image>
```

**Mentions:**

```xml
<ac:link>
  <ri:user ri:userkey="USER_KEY" />
</ac:link>
```

## REST API Usage

### V1 API — Storage Format

```bash
curl -u user:token -X POST \
  -H 'Content-Type: application/json' \
  'https://your-domain.atlassian.net/wiki/rest/api/content/' \
  -d '{
    "type": "page",
    "title": "Page Title",
    "space": {"key": "SPACEKEY"},
    "ancestors": [{"id": "PARENT_PAGE_ID"}],
    "body": {
      "storage": {
        "value": "<p>HTML content here</p>",
        "representation": "storage"
      }
    }
  }'
```

### V1 API — Wiki Markup

```bash
# Use representation: "wiki" instead of "storage"
"body": {
  "wiki": {
    "value": "h1. Title\n\nParagraph text",
    "representation": "wiki"
  }
}
```

### Update Page (increment version)

```json
{
  "id": "PAGE_ID",
  "type": "page",
  "title": "Updated Title",
  "version": { "number": 2 },
  "body": {
    "storage": {
      "value": "<p>Updated content</p>",
      "representation": "storage"
    }
  }
}
```

## Common Mistakes

| Mistake                                               | Fix                                                                        |
| ----------------------------------------------------- | -------------------------------------------------------------------------- |
| Using wiki markup in API `storage` representation     | Use `"representation": "wiki"` or convert to XHTML                         |
| Missing version increment on update                   | Always increment `version.number` from current                             |
| Forgetting `ri:space-key` in cross-space links        | Add `ri:space-key="KEY"` to `ri:page` element                              |
| Using `<ac:macro>` instead of `<ac:structured-macro>` | Modern format uses `ac:structured-macro` (v5.0+)                           |
| Self-closing tags without space before `/`            | Use `<br />` not `<br/>` for XHTML compliance                              |
| Using `ac:rich-text-body` for code macros             | Code macro uses `<ac:plain-text-body><![CDATA[...]]></ac:plain-text-body>` |

## File Reference

- **wiki-markup-reference.md** — Complete wiki markup syntax details
- **storage-format-reference.md** — Complete XHTML storage format with all `ac:` and `ri:` elements
