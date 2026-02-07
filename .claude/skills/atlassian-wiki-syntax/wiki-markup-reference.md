# Confluence Wiki Markup — Complete Reference

> Wiki markup is converted to storage format (XHTML) on save. You cannot edit stored content as wiki markup. Use this for quick input in the editor or via API with `"representation": "wiki"`.

## Text Formatting

```
*bold*
_italic_
-strikethrough-
+underline+
^superscript^
~subscript~
{{monospace}}
??citation??
{color:red}colored text{color}
{color:#FF5630}hex color{color}
```

## Headings

```
h1. Heading 1
h2. Heading 2
h3. Heading 3
h4. Heading 4
h5. Heading 5
h6. Heading 6
```

## Paragraphs & Breaks

```
Paragraph 1 (blank line separates paragraphs)

Paragraph 2

Line break within paragraph: \\
Another line after break

Horizontal rule:
----

Block quote:
bq. This is a block quote
```

## Lists

### Bullet Lists

```
* Item 1
* Item 2
** Sub-item 2a
** Sub-item 2b
*** Sub-sub-item
* Item 3
```

### Numbered Lists

```
# Step 1
# Step 2
## Sub-step 2a
## Sub-step 2b
### Sub-sub-step
# Step 3
```

### Mixed Lists

```
# Numbered item
#* Bullet sub-item
#* Another bullet
# Back to numbered
## Numbered sub
##* Bullet under numbered sub
```

### Square Bullet Lists

```
- Square bullet item
- Another item
```

### Line Break in List

```
* Item with // line break inside
* Next item
```

## Links

### Internal Links

```
[Page Title]                           Link to page in same space
[Page Title#anchor]                    Link to anchor on page
[#anchor]                              Link to anchor on current page
[SPACEKEY:Page Title]                  Link to page in another space
[SPACEKEY:Page Title#anchor]           Link to anchor in another space
[display text|Page Title]              Link with custom display text
[display text|SPACEKEY:Page Title]     Aliased link to another space
[display text|Page Title|tooltip]      Link with tooltip
[~username]                            Link to user profile
```

### External Links

```
[https://example.com]                  URL link
[Example Site|https://example.com]     Aliased URL
[mailto:user@example.com]             Email link
[Send Mail|mailto:user@example.com]   Aliased email
```

### Anchors

```
{anchor:my-anchor}                     Create anchor point

[#my-anchor]                           Link to anchor on same page
[Page Title#my-anchor]                 Link to anchor on another page
```

## Images

### Basic Image Syntax

```
!image.png!                            Attached to current page
!pagename^image.png!                   Attached to different page
!SPACEKEY:pagename^image.png!          Attached to page in other space
!https://example.com/image.png!        External image URL
```

### Image with Attributes

```
!image.png|width=300!
!image.png|height=200!
!image.png|width=300,height=200!
!image.png|align=right!               left, right, center, top, bottom
!image.png|border=1!                  Border width in pixels
!image.png|bordercolor=#ccc!          Border color
!image.png|hspace=10!                 Horizontal whitespace
!image.png|vspace=10!                 Vertical whitespace
!image.png|title=My Image!            Tooltip text
!image.png|alt=Description!           Alt text
!image.png|thumbnail!                 Clickable thumbnail
```

### Combined Attributes

```
!photo.jpg|align=right,border=1,width=300,vspace=4,title=Photo!
```

## Tables

### Basic Table

```
||Heading 1||Heading 2||Heading 3||
|Cell A1|Cell A2|Cell A3|
|Cell B1|Cell B2|Cell B3|
```

### Table with Formatting

```
||Name||Status||Notes||
|*John*|{status:colour=Green|title=Active}|Lead developer|
|_Jane_|{status:colour=Yellow|title=Review}|Designer|
```

### Lists Inside Tables

```
||Feature||Details||
|Authentication|* OAuth 2.0\n* JWT\n* API Key|
|Database|# PostgreSQL\n# Redis|
```

## Macros

### Code Block

```
{code}
Plain code block
{code}

{code:language=java}
public class Hello {
    public static void main(String[] args) {
        System.out.println("Hello");
    }
}
{code}

{code:title=Example|language=javascript|linenumbers=true|firstline=1|collapse=true|theme=Default}
function hello() {
    return "world";
}
{code}
```

**Supported languages:** actionscript3, bash, csharp, coldfusion, cpp, css, delphi, diff, erlang, groovy, html/xml, java, javafx, javascript, perl, php, powershell, python, ruby, scala, sql, vb, yaml, and 80+ others.

**Code themes:** Default, Django, Emacs, FadeToGrey, Midnight, RDark, Eclipse, Confluence.

### Info / Note / Warning / Tip

```
{info}Info message{info}
{info:title=Information|icon=true}Info with title{info}

{note}Note message{note}
{note:title=Important|icon=false}Note without icon{note}

{warning}Warning message{warning}
{warning:title=Danger}Critical warning{warning}

{tip}Tip message{tip}
{tip:title=Pro Tip}Helpful tip{tip}
```

### Panel

```
{panel}Simple panel{panel}

{panel:title=My Panel}Panel with title{panel}

{panel:title=Styled Panel|borderStyle=dashed|borderColor=#ccc|titleBGColor=#F7D6C1|titleColor=#000|bgColor=#FFFFCE}
Fully styled panel content
{panel}
```

**Panel parameters:** title, borderStyle (solid/dashed/none), borderColor, titleBGColor, titleColor, bgColor.

### Expand (Collapsible)

```
{expand}
Hidden content shown when expanded
{expand}

{expand:Click to see details}
Content with custom expand label
{expand}
```

### Table of Contents

```
{toc}

{toc:maxLevel=3|minLevel=1|type=list|style=square|printable=true}

{toc:type=flat|separator=pipe|maxLevel=2}
```

**TOC parameters:** type (list/flat), style (disc/square/circle/none), maxLevel, minLevel, separator (for flat), printable, outline, indent.

### Noformat

```
{noformat}
This text preserves    spacing and
  is rendered in a monospace font
    with no wiki formatting applied.
{noformat}

{noformat:nopanel=true}
No surrounding panel box
{noformat}
```

### Excerpt

```
{excerpt}
This text can be reused on other pages via excerpt-include macro.
{excerpt}

{excerpt:hidden=true|atlassian-macro-output-type=BLOCK}
Hidden excerpt for reuse only
{excerpt}
```

### Include Page

```
{include:Page Title}
{include:SPACEKEY:Page Title}
```

### Children Display

```
{children}
{children:depth=2|sort=title|all=true}
{children:reverse=true|sort=creation|style=h3|page=Parent Page}
```

**Children parameters:** depth, sort (title/creation/modified), reverse, all, style (h1-h6), page, first, excerptType.

### Section & Column Layout

```
{section}
{column:width=50%}
Left column content
{column}
{column:width=50%}
Right column content
{column}
{section}

{section:border=true}
{column:width=30%}Sidebar{column}
{column:width=70%}Main content{column}
{section}
```

### Status Lozenge

```
{status:colour=Green|title=Done}
{status:colour=Yellow|title=In Progress}
{status:colour=Red|title=Blocked}
{status:colour=Blue|title=New}
{status:colour=Grey|title=On Hold|subtle=true}
```

**Status colours:** Green, Yellow, Red, Blue, Grey.

### JIRA Issues

```
{jira:PROJ-123}
{jira:key=PROJ-123}
{jira:jqlQuery=project=PROJ AND status="Open"|columns=key,summary,status|count=true}
```

### Other Common Macros

```
{recently-updated:spaces=SPACEKEY|max=10|types=page}
{content-by-label:labels=my-label|spaces=SPACEKEY|max=20|sort=modified}
{attachments:patterns=.*\\.pdf|sort=date}
{page-properties}||Key||Value||{page-properties}
{livesearch:spaceKey=SPACEKEY|placeholder=Search...}
```

## Escaping Special Characters

Use backslash `\` to escape wiki markup characters:

```
\*not bold\*
\_not italic\_
\-not strikethrough\-
\+not underline\+
\{not a macro\}
\[not a link\]
\!not an image\!
```

## Emoticons

```
:)  :D  ;)  :(  :P  (y)  (n)  (i)  (/)  (x)
(!)  (+)  (-)  (?)  (on)  (off)  (*)  (*r)  (*g)  (*b)
```
