# Jira Text Formatting Complete Reference

## Platform Differences

| Feature    | Jira Cloud                                     | Jira Data Center/Server |
| ---------- | ---------------------------------------------- | ----------------------- |
| Editor     | Rich-text (WYSIWYG) + Markdown                 | Wiki markup renderer    |
| Macros     | Slash commands (`/`)                           | Curly braces `{macro}`  |
| Tables     | Markdown-style                                 | Double-pipe headers     |
| Formatting | Markdown syntax                                | Wiki notation           |
| API input  | ADF (Atlassian Document Format) or wiki markup | Wiki markup             |

**Important:** Jira Cloud's rich-text editor accepts both Markdown AND wiki markup via paste/API. The slash command `/` replaces curly-brace macros in the UI.

## Text Effects - Wiki Markup (Data Center/Server)

```
*bold*                          Bold text
_italic_                        Italic text
-strikethrough-                 Strikethrough
+underline+                     Underlined text
^superscript^                   Superscript
~subscript~                     Subscript
{{monospace}}                   Monospace/inline code
{color:red}red text{color}      Colored text
{color:#FF5630}hex color{color} Custom hex color
??citation??                    Citation (italicized with source indicator)
```

**Combining effects:**

```
*_bold italic_*
*-bold strikethrough-*
+_underline italic_+
```

## Text Effects - Markdown (Cloud)

```
**bold**                        Bold text
*italic*                        Italic text
~~strikethrough~~               Strikethrough
`inline code`                   Monospace/inline code
> blockquote                    Blockquote
```

## Headings

**Wiki markup:**

```
h1. Largest Heading
h2. Large Heading
h3. Medium Heading
h4. Small Heading
h5. Smaller Heading
h6. Smallest Heading
```

**Markdown (Cloud):**

```
# Heading 1
## Heading 2
### Heading 3
#### Heading 4
##### Heading 5
###### Heading 6
```

## Lists

**Wiki markup - Unordered:**

```
* Item 1
* Item 2
** Nested item
** Another nested
*** Deep nested
* Item 3
```

**Wiki markup - Ordered:**

```
# First
# Second
## Nested ordered
## Another nested
# Third
```

**Wiki markup - Mixed:**

```
# Ordered item
#* Unordered sub-item
#* Another sub-item
# Second ordered
```

**Markdown (Cloud):**

```
- Item 1
- Item 2
  - Nested
- Item 3

1. First
2. Second
   1. Nested
3. Third
```

## Links

**Wiki markup:**

```
[https://example.com]                     Plain URL
[Example|https://example.com]             Named link
[mailto:user@example.com]                 Email link
[Example|https://example.com|Click here]  Link with tooltip
{anchor:section-name}                     Create anchor
[#section-name]                           Link to anchor on same page
[PROJ-123]                                Link to issue
[~username]                               Link to user profile (@mention)
[^attachment.pdf]                          Link to attachment
```

**Markdown (Cloud):**

```
https://example.com              Auto-linked URL
[Example](https://example.com)   Named link
@username                        Mention user
PROJ-123                         Auto-linked issue key
```

## Images

**Wiki markup:**

```
!image.png!                                   Attached image
!image.png|width=300!                         With width
!image.png|width=300,height=200!              With dimensions
!image.png|thumbnail!                         Thumbnail
!image.png|align=center!                      Alignment
!https://example.com/image.png!               External image
!image.png|alt="Description"!                 With alt text
```

**Markdown (Cloud):**

```
![alt text](https://example.com/image.png)
```

## Tables

**Wiki markup:**

```
||Heading 1||Heading 2||Heading 3||
|Cell 1-1|Cell 1-2|Cell 1-3|
|Cell 2-1|Cell 2-2|Cell 2-3|
```

**Markdown (Cloud):**

```
| Heading 1 | Heading 2 | Heading 3 |
|-----------|-----------|-----------|
| Cell 1-1  | Cell 1-2  | Cell 1-3  |
| Cell 2-1  | Cell 2-2  | Cell 2-3  |
```

**Note:** Wiki markup tables don't support colspan or rowspan natively.

## Code Blocks

**Wiki markup:**

```
{code}
// Default code block (no language)
function hello() { return "world"; }
{code}

{code:java}
// With language syntax highlighting
public class Hello {
    public static void main(String[] args) {
        System.out.println("Hello");
    }
}
{code}

{code:title=Example.js|language=javascript}
// With title and language
const x = 42;
{code}

{code:title=Config|borderStyle=solid|theme=Midnight|linenumbers=true|language=xml}
<config>
  <setting key="value"/>
</config>
{code}
```

**Supported languages:** actionscript, ada, applescript, bash, c, c#, c++, css, erlang, go, groovy, haskell, html, java, javascript, json, lua, none, nyan, objc, perl, php, python, r, ruby, scala, sql, swift, visualbasic, xml, yaml

**Code block parameters:**
| Parameter | Values | Example |
|-----------|--------|---------|
| `language` | See list above | `language=python` |
| `title` | Any string | `title=Example` |
| `borderStyle` | solid, dashed, none | `borderStyle=solid` |
| `theme` | Default, Emacs, Django, etc. | `theme=Midnight` |
| `linenumbers` | true, false | `linenumbers=true` |
| `collapse` | true, false | `collapse=true` |
| `firstline` | number | `firstline=10` |

**Inline code (wiki markup):**

```
{{inline code here}}
```

**Markdown (Cloud):**

````
`inline code`

```javascript
// Code block with language
const x = 42;
```
````

## Noformat Block

Preserves text exactly as written, no formatting applied:

```
{noformat}
This text is *not* _formatted_.
It preserves spacing    and    alignment.
{noformat}

{noformat:title=Raw Output|bgColor=#F4F5F7}
Output with title and background color
{noformat}
```

## Panels

**Wiki markup:**

```
{panel}
Default panel with no title
{panel}

{panel:title=Important Note}
Panel with title
{panel}

{panel:title=Alert|borderStyle=dashed|borderColor=#ccc|titleBGColor=#F7D6C1|bgColor=#FFFFCE}
Fully customized panel
{panel}
```

**Panel parameters:**
| Parameter | Description | Example |
|-----------|-------------|---------|
| `title` | Panel title | `title=Note` |
| `borderStyle` | solid, dashed | `borderStyle=solid` |
| `borderColor` | Hex color | `borderColor=#ccc` |
| `borderWidth` | Width in px | `borderWidth=2` |
| `bgColor` | Background | `bgColor=#EAE6FF` |
| `titleBGColor` | Title background | `titleBGColor=#F7D6C1` |
| `titleColor` | Title text color | `titleColor=#403294` |

**Info/Warning/Note panels (shorthand):**

```
{info:title=Information}
Blue info panel. Use for helpful information.
{info}

{note:title=Note}
Yellow note panel. Use for important notes.
{note}

{warning:title=Warning}
Red warning panel. Use for warnings.
{warning}

{tip:title=Pro Tip}
Green tip panel. Use for tips and best practices.
{tip}
```

**Panel colors for API (Jira Cloud ADF panels):**
| Type | Background Color |
|------|-----------------|
| Info | `#DEEBFF` |
| Note | `#EAE6FF` |
| Success | `#E3FCEF` |
| Warning | `#FFFAE6` |
| Error | `#FFEBE6` |

## Blockquotes

**Wiki markup:**

```
bq. This is a single-paragraph blockquote.

{quote}
Multi-line blockquote.
Can span multiple paragraphs.
{quote}
```

**Markdown (Cloud):**

```
> This is a blockquote
> spanning multiple lines
```

## Text Breaks

```
Line 1\\Line 2               Force line break (wiki markup)
Line 1\nLine 2                New paragraph (empty line)
----                          Horizontal rule (wiki markup)
---                           Horizontal rule (markdown/cloud)
```

## Emoticons

**Wiki markup notation:**
| Emoticon | Code | Emoticon | Code |
|----------|------|----------|------|
| Smile | `:)` | Sad | `:(` |
| Tongue | `:P` | Big grin | `:D` |
| Wink | `;)` | Thumbs up | `(y)` |
| Thumbs down | `(n)` | Info | `(i)` |
| Check | `(/)` | Error | `(x)` |
| Warning | `(!)` | Plus | `(+)` |
| Minus | `(-)` | Question | `(?)` |
| Light on | `(on)` | Light off | `(off)` |
| Star yellow | `(*)` | Star red | `(*r)` |
| Star green | `(*g)` | Star blue | `(*b)` |
| Heart | `<3` | Broken heart | `</3` |

**Jira Cloud:** Type `:` followed by emoji name to search and insert emoji. Supports standard Unicode emoji, Atlassian custom emoji, and site-uploaded custom emoji.

## Mentions

**Wiki markup:**

```
[~username]           Mention by username
[~accountId:5a...]    Mention by account ID (Cloud)
```

**Markdown (Cloud):**

```
@username             Type @ then search for user
```

## Escaping Special Characters

To prevent wiki markup from being interpreted:

```
\*not bold\*          Backslash escapes (wiki markup)
\\not a line break    Double backslash escape

{noformat}*not bold*{noformat}    Use noformat block
```

## Smart Values (Automation)

Smart values are used in Jira Automation rules to reference issue data dynamically.

### Basic Smart Values

```
{{issue.key}}                    Issue key (e.g., PROJ-123)
{{issue.summary}}                Issue summary
{{issue.description}}            Issue description
{{issue.status.name}}            Status name
{{issue.priority.name}}          Priority name
{{issue.assignee.displayName}}   Assignee name
{{issue.reporter.displayName}}   Reporter name
{{issue.created}}                Created date
{{issue.updated}}                Updated date
{{issue.labels}}                 Labels (comma-separated)
{{issue.fixVersions}}            Fix versions
{{issue.components}}             Components
{{issue.url}}                    Issue URL
{{issue.project.key}}            Project key
{{issue.sprint.name}}            Sprint name
```

### Conditional Logic

```
{{#if(issue.assignee)}}
  Assigned to: {{issue.assignee.displayName}}
{{/if}}

{{#if(issue.priority.name.equals("High"))}}
  HIGH PRIORITY
{{/if}}

{{#if(not(issue.labels.isEmpty))}}
  Labels: {{issue.labels}}
{{/if}}

{{if(issue.duedate, "Has due date", "No due date")}}
```

### Math Expressions

```
{{issue.customfield_10001.plus(5)}}      Add
{{issue.customfield_10001.minus(2)}}     Subtract
{{issue.customfield_10001.multiply(3)}}  Multiply
{{issue.customfield_10001.divide(2)}}    Divide
{{issue.customfield_10001.abs}}          Absolute value
```

### Date Formatting

```
{{issue.created.format("dd/MM/yyyy")}}          Date format
{{issue.created.format("yyyy-MM-dd HH:mm")}}    DateTime format
{{issue.created.plusDays(7)}}                     Add days
{{issue.created.minusWeeks(1)}}                  Subtract weeks
{{now.format("yyyy-MM-dd")}}                     Current date
```

### String Operations

```
{{issue.summary.toLowerCase}}                    Lowercase
{{issue.summary.toUpperCase}}                    Uppercase
{{issue.summary.substring(0, 50)}}               Substring
{{issue.summary.replace("old", "new")}}          Replace
{{issue.summary.length}}                         String length
{{issue.labels.join(", ")}}                      Join list
{{issue.labels.size}}                            List size
```
