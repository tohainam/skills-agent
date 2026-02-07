# Atlassian Document Format (ADF) Complete Reference

## Overview

ADF is the JSON-based rich text format used by Jira Cloud REST API v3 for `description`, `comment`, `environment`, and textarea custom fields. **DC/Server API v2 uses wiki markup strings instead.**

**JSON Schema:** http://go.atlassian.com/adf-json-schema
**Playground:** https://developer.atlassian.com/cloud/jira/platform/apis/document/playground/

## Document Root

Every ADF document starts with:

```json
{
  "version": 1,
  "type": "doc",
  "content": [
    // Block nodes here
  ]
}
```

## Block Nodes

Top-level structural elements inside `content` array.

### Paragraph

```json
{
  "type": "paragraph",
  "content": [{ "type": "text", "text": "Hello world" }]
}
```

### Heading (h1-h6)

```json
{
  "type": "heading",
  "attrs": { "level": 2 },
  "content": [{ "type": "text", "text": "Section Title" }]
}
```

### Bullet List

```json
{
  "type": "bulletList",
  "content": [
    {
      "type": "listItem",
      "content": [
        {
          "type": "paragraph",
          "content": [{ "type": "text", "text": "Item 1" }]
        }
      ]
    },
    {
      "type": "listItem",
      "content": [
        {
          "type": "paragraph",
          "content": [{ "type": "text", "text": "Item 2" }]
        },
        {
          "type": "bulletList",
          "content": [
            {
              "type": "listItem",
              "content": [
                {
                  "type": "paragraph",
                  "content": [{ "type": "text", "text": "Nested item" }]
                }
              ]
            }
          ]
        }
      ]
    }
  ]
}
```

### Ordered List

```json
{
  "type": "orderedList",
  "attrs": { "order": 1 },
  "content": [
    {
      "type": "listItem",
      "content": [
        {
          "type": "paragraph",
          "content": [{ "type": "text", "text": "Step 1" }]
        }
      ]
    },
    {
      "type": "listItem",
      "content": [
        {
          "type": "paragraph",
          "content": [{ "type": "text", "text": "Step 2" }]
        }
      ]
    }
  ]
}
```

### Code Block

```json
{
  "type": "codeBlock",
  "attrs": { "language": "python" },
  "content": [{ "type": "text", "text": "def hello():\n    print('Hello!')" }]
}
```

**Supported languages:** `abap`, `actionscript`, `ada`, `arduino`, `bash`, `c`, `csharp`, `cpp`, `css`, `clojure`, `coffeescript`, `d`, `dart`, `delphi`, `elixir`, `erlang`, `fortran`, `foxpro`, `go`, `graphql`, `groovy`, `haskell`, `haxe`, `html`, `java`, `javascript`, `json`, `julia`, `kotlin`, `latex`, `lua`, `mathematica`, `matlab`, `objectivec`, `ocaml`, `perl`, `php`, `powershell`, `prolog`, `puppet`, `python`, `qml`, `r`, `ruby`, `rust`, `sass`, `scala`, `scheme`, `shell`, `smalltalk`, `sql`, `swift`, `tcl`, `tsx`, `typescript`, `vbnet`, `verilog`, `vhdl`, `xml`, `yaml`

### Blockquote

```json
{
  "type": "blockquote",
  "content": [
    {
      "type": "paragraph",
      "content": [{ "type": "text", "text": "This is a quote" }]
    }
  ]
}
```

### Horizontal Rule

```json
{
  "type": "rule"
}
```

### Panel

```json
{
  "type": "panel",
  "attrs": { "panelType": "info" },
  "content": [
    {
      "type": "paragraph",
      "content": [{ "type": "text", "text": "Important information here" }]
    }
  ]
}
```

**Panel types:** `info` (blue), `note` (purple), `success` (green), `warning` (yellow), `error` (red)

### Table

```json
{
  "type": "table",
  "attrs": { "isNumberColumnEnabled": false, "layout": "default" },
  "content": [
    {
      "type": "tableRow",
      "content": [
        {
          "type": "tableHeader",
          "attrs": {},
          "content": [
            {
              "type": "paragraph",
              "content": [{ "type": "text", "text": "Name" }]
            }
          ]
        },
        {
          "type": "tableHeader",
          "attrs": {},
          "content": [
            {
              "type": "paragraph",
              "content": [{ "type": "text", "text": "Value" }]
            }
          ]
        }
      ]
    },
    {
      "type": "tableRow",
      "content": [
        {
          "type": "tableCell",
          "attrs": {},
          "content": [
            {
              "type": "paragraph",
              "content": [{ "type": "text", "text": "Status" }]
            }
          ]
        },
        {
          "type": "tableCell",
          "attrs": {},
          "content": [
            {
              "type": "paragraph",
              "content": [{ "type": "text", "text": "Active" }]
            }
          ]
        }
      ]
    }
  ]
}
```

**Table cell attrs:** `colspan` (number), `rowspan` (number), `colwidth` (array of numbers), `background` (hex color)

### Expand (Collapsible)

```json
{
  "type": "expand",
  "attrs": { "title": "Click to expand" },
  "content": [
    {
      "type": "paragraph",
      "content": [{ "type": "text", "text": "Hidden content here" }]
    }
  ]
}
```

### Media (Image/File)

```json
{
  "type": "mediaSingle",
  "attrs": { "layout": "center" },
  "content": [
    {
      "type": "media",
      "attrs": {
        "type": "file",
        "id": "attachment-id-here",
        "collection": "jira-attachment-collection"
      }
    }
  ]
}
```

**Media layouts:** `center`, `wide`, `full-width`, `wrap-left`, `wrap-right`

## Inline Nodes

Used inside block node `content` arrays alongside text nodes.

### Text (with Marks)

```json
{ "type": "text", "text": "plain text" }
{ "type": "text", "text": "bold", "marks": [{ "type": "strong" }] }
{ "type": "text", "text": "italic", "marks": [{ "type": "em" }] }
{ "type": "text", "text": "bold italic", "marks": [{ "type": "strong" }, { "type": "em" }] }
{ "type": "text", "text": "code", "marks": [{ "type": "code" }] }
{ "type": "text", "text": "strikethrough", "marks": [{ "type": "strike" }] }
{ "type": "text", "text": "underline", "marks": [{ "type": "underline" }] }
{ "type": "text", "text": "red text", "marks": [{ "type": "textColor", "attrs": { "color": "#FF5630" } }] }
{ "type": "text", "text": "superscript", "marks": [{ "type": "subsup", "attrs": { "type": "sup" } }] }
{ "type": "text", "text": "subscript", "marks": [{ "type": "subsup", "attrs": { "type": "sub" } }] }
```

### Link

```json
{
  "type": "text",
  "text": "Click here",
  "marks": [
    {
      "type": "link",
      "attrs": {
        "href": "https://example.com",
        "title": "Example Site"
      }
    }
  ]
}
```

### Mention (@user)

```json
{
  "type": "mention",
  "attrs": {
    "id": "5b10ac8d82e05b22cc7d4ef5",
    "text": "@John Doe",
    "accessLevel": ""
  }
}
```

### Emoji

```json
{
  "type": "emoji",
  "attrs": {
    "shortName": ":thumbsup:",
    "id": "1f44d",
    "text": "thumbsup"
  }
}
```

### Date

```json
{
  "type": "date",
  "attrs": {
    "timestamp": "1707264000000"
  }
}
```

### Status Badge

```json
{
  "type": "status",
  "attrs": {
    "text": "IN PROGRESS",
    "color": "blue",
    "localId": "unique-id",
    "style": ""
  }
}
```

**Status colors:** `neutral`, `purple`, `blue`, `red`, `yellow`, `green`

### Hard Break (Line Break)

```json
{ "type": "hardBreak" }
```

### Inline Card (Smart Link)

```json
{
  "type": "inlineCard",
  "attrs": {
    "url": "https://your-domain.atlassian.net/browse/PROJ-123"
  }
}
```

## All Marks (Text Formatting)

| Mark        | Attrs                  | Example                 |
| ----------- | ---------------------- | ----------------------- |
| `strong`    | —                      | **Bold text**           |
| `em`        | —                      | _Italic text_           |
| `strike`    | —                      | ~~Strikethrough~~       |
| `underline` | —                      | Underlined text         |
| `code`      | —                      | `Inline code`           |
| `link`      | `href`, `title`        | [Link text](url)        |
| `textColor` | `color` (hex)          | Colored text            |
| `subsup`    | `type`: `sup` or `sub` | Superscript / Subscript |

**Multiple marks** can be applied to same text node:

```json
{
  "type": "text",
  "text": "bold red link",
  "marks": [
    { "type": "strong" },
    { "type": "textColor", "attrs": { "color": "#FF5630" } },
    { "type": "link", "attrs": { "href": "https://example.com" } }
  ]
}
```

## Complete Example: Issue Description

```json
{
  "version": 1,
  "type": "doc",
  "content": [
    {
      "type": "heading",
      "attrs": { "level": 2 },
      "content": [{ "type": "text", "text": "Bug Report: Login Failure" }]
    },
    {
      "type": "panel",
      "attrs": { "panelType": "error" },
      "content": [
        {
          "type": "paragraph",
          "content": [
            {
              "type": "text",
              "text": "Critical",
              "marks": [{ "type": "strong" }]
            },
            {
              "type": "text",
              "text": " — Production users affected since 2026-02-07"
            }
          ]
        }
      ]
    },
    {
      "type": "heading",
      "attrs": { "level": 3 },
      "content": [{ "type": "text", "text": "Steps to Reproduce" }]
    },
    {
      "type": "orderedList",
      "attrs": { "order": 1 },
      "content": [
        {
          "type": "listItem",
          "content": [
            {
              "type": "paragraph",
              "content": [
                { "type": "text", "text": "Navigate to " },
                {
                  "type": "text",
                  "text": "/login",
                  "marks": [{ "type": "code" }]
                }
              ]
            }
          ]
        },
        {
          "type": "listItem",
          "content": [
            {
              "type": "paragraph",
              "content": [{ "type": "text", "text": "Enter valid credentials" }]
            }
          ]
        },
        {
          "type": "listItem",
          "content": [
            {
              "type": "paragraph",
              "content": [
                { "type": "text", "text": "Click " },
                {
                  "type": "text",
                  "text": "Submit",
                  "marks": [{ "type": "strong" }]
                }
              ]
            }
          ]
        }
      ]
    },
    {
      "type": "heading",
      "attrs": { "level": 3 },
      "content": [{ "type": "text", "text": "Expected vs Actual" }]
    },
    {
      "type": "table",
      "attrs": { "isNumberColumnEnabled": false, "layout": "default" },
      "content": [
        {
          "type": "tableRow",
          "content": [
            {
              "type": "tableHeader",
              "attrs": {},
              "content": [
                {
                  "type": "paragraph",
                  "content": [{ "type": "text", "text": "Expected" }]
                }
              ]
            },
            {
              "type": "tableHeader",
              "attrs": {},
              "content": [
                {
                  "type": "paragraph",
                  "content": [{ "type": "text", "text": "Actual" }]
                }
              ]
            }
          ]
        },
        {
          "type": "tableRow",
          "content": [
            {
              "type": "tableCell",
              "attrs": {},
              "content": [
                {
                  "type": "paragraph",
                  "content": [
                    { "type": "text", "text": "Redirect to dashboard" }
                  ]
                }
              ]
            },
            {
              "type": "tableCell",
              "attrs": {},
              "content": [
                {
                  "type": "paragraph",
                  "content": [
                    {
                      "type": "text",
                      "text": "500 Internal Server Error",
                      "marks": [
                        { "type": "textColor", "attrs": { "color": "#FF5630" } }
                      ]
                    }
                  ]
                }
              ]
            }
          ]
        }
      ]
    },
    {
      "type": "heading",
      "attrs": { "level": 3 },
      "content": [{ "type": "text", "text": "Error Log" }]
    },
    {
      "type": "codeBlock",
      "attrs": { "language": "json" },
      "content": [
        {
          "type": "text",
          "text": "{\n  \"error\": \"NullPointerException\",\n  \"stack\": \"at com.app.auth.LoginService.authenticate(LoginService.java:42)\"\n}"
        }
      ]
    },
    {
      "type": "paragraph",
      "content": [
        { "type": "text", "text": "CC: " },
        {
          "type": "mention",
          "attrs": { "id": "5b10ac8d82e05b22cc7d4ef5", "text": "@Tech Lead" }
        },
        { "type": "text", "text": " — please prioritize. Due date: " },
        { "type": "date", "attrs": { "timestamp": "1707523200000" } }
      ]
    }
  ]
}
```

## Wiki Markup to ADF Conversion Quick Reference

| Wiki Markup                 | ADF Equivalent                                                  |
| --------------------------- | --------------------------------------------------------------- | --- | --- | ------------------------------ | --- | --- | -------------------------------- |
| `*bold*`                    | `marks: [{"type": "strong"}]`                                   |
| `_italic_`                  | `marks: [{"type": "em"}]`                                       |
| `-strikethrough-`           | `marks: [{"type": "strike"}]`                                   |
| `+underline+`               | `marks: [{"type": "underline"}]`                                |
| `{{monospace}}`             | `marks: [{"type": "code"}]`                                     |
| `{color:red}text{color}`    | `marks: [{"type": "textColor", "attrs": {"color": "#FF5630"}}]` |
| `h1. Title`                 | `{"type": "heading", "attrs": {"level": 1}}`                    |
| `* item`                    | `bulletList > listItem > paragraph`                             |
| `# item`                    | `orderedList > listItem > paragraph`                            |
| `{code:java}...{code}`      | `{"type": "codeBlock", "attrs": {"language": "java"}}`          |
| `{panel:title=X}...{panel}` | `{"type": "panel", "attrs": {"panelType": "info"}}`             |
| `{info}...{info}`           | `{"type": "panel", "attrs": {"panelType": "info"}}`             |
| `{warning}...{warning}`     | `{"type": "panel", "attrs": {"panelType": "warning"}}`          |
| `{note}...{note}`           | `{"type": "panel", "attrs": {"panelType": "note"}}`             |
| `{tip}...{tip}`             | `{"type": "panel", "attrs": {"panelType": "success"}}`          |
| `[title\|url]`              | `marks: [{"type": "link", "attrs": {"href": "url"}}]`           |
| `[~username]`               | `{"type": "mention", "attrs": {"id": "accountId"}}`             |
| `----`                      | `{"type": "rule"}`                                              |
| `\\`                        | `{"type": "hardBreak"}`                                         |
| `                           |                                                                 | H1  |     | H2                             |     | `   | `table > tableRow > tableHeader` |
| `                           | C1                                                              | C2  | `   | `table > tableRow > tableCell` |

## Client Libraries

- **JavaScript:** `@atlaskit/adf-utils`, `@atlaskit/adf-schema`
- **Playground:** https://developer.atlassian.com/cloud/jira/platform/apis/document/playground/
