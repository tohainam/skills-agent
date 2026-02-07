# Confluence Storage Format (XHTML) — Complete Reference

> Storage format is XML-based (referred to as "XHTML-based" by Atlassian). Uses `ac:` namespace (Atlassian Confluence) and `ri:` namespace (Resource Identifier) for Confluence-specific elements. Standard HTML elements also work.

## Namespaces

```xml
<!-- These namespaces are implicit in Confluence storage format -->
<!-- ac: = Atlassian Confluence elements -->
<!-- ri: = Resource Identifier elements -->
```

## Standard HTML Elements

All standard XHTML elements are supported:

```xml
<!-- Text -->
<p>Paragraph</p>
<h1>Heading 1</h1> through <h6>Heading 6</h6>
<strong>Bold</strong> or <b>Bold</b>
<em>Italic</em> or <i>Italic</i>
<u>Underline</u>
<s>Strikethrough</s> or <del>Strikethrough</del>
<code>Monospace</code> or <tt>Monospace</tt>
<sub>Subscript</sub>
<sup>Superscript</sup>
<br />
<hr />
<pre>Preformatted text</pre>
<blockquote><p>Block quote</p></blockquote>

<!-- Lists -->
<ul>
  <li>Bullet item</li>
  <li>Another item
    <ul><li>Nested item</li></ul>
  </li>
</ul>

<ol>
  <li>Numbered item</li>
  <li>Another item
    <ol><li>Nested numbered</li></ol>
  </li>
</ol>

<!-- Tables -->
<table>
  <thead>
    <tr>
      <th>Header 1</th>
      <th>Header 2</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td>Cell 1</td>
      <td>Cell 2</td>
    </tr>
  </tbody>
</table>

<!-- Table with column widths and styles -->
<table>
  <colgroup>
    <col style="width: 30%;" />
    <col style="width: 70%;" />
  </colgroup>
  <tbody>
    <tr>
      <th>Name</th>
      <td>Value</td>
    </tr>
  </tbody>
</table>

<!-- Text color and styling -->
<span style="color: rgb(255,0,0);">Red text</span>
<span style="color: #FF5630;">Hex color text</span>
```

## Links — ac:link

### Link to Page (Same Space)
```xml
<ac:link>
  <ri:page ri:content-title="Page Title" />
</ac:link>
```

### Link to Page (Another Space)
```xml
<ac:link>
  <ri:page ri:content-title="Page Title" ri:space-key="SPACEKEY" />
</ac:link>
```

### Link with Display Text
```xml
<ac:link>
  <ri:page ri:content-title="Page Title" ri:space-key="SPACEKEY" />
  <ac:link-body>Custom Display Text</ac:link-body>
</ac:link>
```

### Link with Rich Text Body
```xml
<ac:link>
  <ri:page ri:content-title="Page Title" />
  <ac:link-body>Some <strong>Rich</strong> <em>Text</em></ac:link-body>
</ac:link>
```

**Permitted tags in `ac:link-body`:** `<b>`, `<strong>`, `<em>`, `<i>`, `<code>`, `<tt>`, `<sub>`, `<sup>`, `<br>`, `<span>`.

### Link with Plain Text Body
```xml
<ac:link>
  <ri:page ri:content-title="Page Title" />
  <ac:plain-text-link-body><![CDATA[Plain text link]]></ac:plain-text-link-body>
</ac:link>
```

### Link to Anchor
```xml
<ac:link ac:anchor="section-name">
  <ri:page ri:content-title="Page Title" />
  <ac:link-body>Go to section</ac:link-body>
</ac:link>

<!-- Anchor on same page -->
<ac:link ac:anchor="section-name">
  <ac:link-body>Jump to section</ac:link-body>
</ac:link>
```

### Link to Attachment
```xml
<ac:link>
  <ri:attachment ri:filename="document.pdf" />
  <ac:plain-text-link-body><![CDATA[Download PDF]]></ac:plain-text-link-body>
</ac:link>

<!-- Attachment on another page -->
<ac:link>
  <ri:attachment ri:filename="doc.pdf">
    <ri:page ri:content-title="Other Page" ri:space-key="SPACEKEY" />
  </ri:attachment>
  <ac:link-body>Document</ac:link-body>
</ac:link>
```

### Link to Blog Post
```xml
<ac:link>
  <ri:blog-post ri:content-title="Blog Post Title" ri:space-key="SPACEKEY" />
  <ac:link-body>Read the blog</ac:link-body>
</ac:link>
```

### Link to User Profile (Mention)
```xml
<ac:link>
  <ri:user ri:userkey="USER_KEY_HERE" />
</ac:link>

<!-- With account ID (Cloud) -->
<ac:link>
  <ri:user ri:account-id="ACCOUNT_ID_HERE" />
</ac:link>
```

### External URL Link
```xml
<a href="https://example.com">Example Site</a>

<!-- Mail link -->
<a href="mailto:user@example.com">Send Email</a>
```

### Card Appearance Link (Cloud)
```xml
<ac:link ac:card-appearance="inline">
  <ri:page ri:space-key="SPACEKEY" ri:content-title="Page Title" ri:version-at-save="1" />
  <ac:link-body>Page Title</ac:link-body>
</ac:link>
```

## Images — ac:image

### Attached Image
```xml
<ac:image>
  <ri:attachment ri:filename="photo.png" />
</ac:image>
```

### Image with Dimensions
```xml
<ac:image ac:width="500" ac:height="300">
  <ri:attachment ri:filename="photo.png" />
</ac:image>
```

### Image with Alignment
```xml
<ac:image ac:align="center" ac:layout="center">
  <ri:attachment ri:filename="banner.png" />
</ac:image>
```

### Image with All Attributes
```xml
<ac:image
  ac:align="right"
  ac:border="true"
  ac:width="400"
  ac:height="250"
  ac:alt="Description of image"
  ac:title="Image tooltip"
  ac:thumbnail="true"
  ac:original-height="1000"
  ac:original-width="1600">
  <ri:attachment ri:filename="photo.jpg" ri:version-at-save="1" />
</ac:image>
```

### External Image (URL)
```xml
<ac:image>
  <ri:url ri:value="https://example.com/image.png" />
</ac:image>
```

### Image from Another Page
```xml
<ac:image>
  <ri:attachment ri:filename="logo.png">
    <ri:page ri:content-title="Assets Page" ri:space-key="SPACEKEY" />
  </ri:attachment>
</ac:image>
```

## Macros — ac:structured-macro

### General Macro Structure
```xml
<!-- Macro with rich text body (HTML content) -->
<ac:structured-macro ac:name="macro-name" ac:schema-version="1">
  <ac:parameter ac:name="param1">value1</ac:parameter>
  <ac:parameter ac:name="param2">value2</ac:parameter>
  <ac:rich-text-body>
    <p>Rich HTML content here</p>
  </ac:rich-text-body>
</ac:structured-macro>

<!-- Macro with plain text body (code, raw text) -->
<ac:structured-macro ac:name="macro-name">
  <ac:parameter ac:name="param1">value1</ac:parameter>
  <ac:plain-text-body><![CDATA[Plain text content]]></ac:plain-text-body>
</ac:structured-macro>

<!-- Macro without body -->
<ac:structured-macro ac:name="macro-name">
  <ac:parameter ac:name="param1">value1</ac:parameter>
</ac:structured-macro>

<!-- Macro with default parameter -->
<ac:structured-macro ac:name="macro-name">
  <ac:default-parameter>default value</ac:default-parameter>
</ac:structured-macro>
```

### Code Block Macro
```xml
<ac:structured-macro ac:name="code">
  <ac:parameter ac:name="language">javascript</ac:parameter>
  <ac:parameter ac:name="title">Example Code</ac:parameter>
  <ac:parameter ac:name="linenumbers">true</ac:parameter>
  <ac:parameter ac:name="firstline">1</ac:parameter>
  <ac:parameter ac:name="collapse">false</ac:parameter>
  <ac:parameter ac:name="theme">Default</ac:parameter>
  <ac:plain-text-body><![CDATA[function hello() {
  return "world";
}]]></ac:plain-text-body>
</ac:structured-macro>
```

### Info Macro
```xml
<ac:structured-macro ac:name="info">
  <ac:parameter ac:name="title">Information</ac:parameter>
  <ac:parameter ac:name="icon">true</ac:parameter>
  <ac:rich-text-body>
    <p>This is <em>important</em> information.</p>
  </ac:rich-text-body>
</ac:structured-macro>
```

### Note Macro
```xml
<ac:structured-macro ac:name="note">
  <ac:parameter ac:name="title">Please Note</ac:parameter>
  <ac:rich-text-body>
    <p>This is a note with important details.</p>
  </ac:rich-text-body>
</ac:structured-macro>
```

### Warning Macro
```xml
<ac:structured-macro ac:name="warning">
  <ac:parameter ac:name="title">Warning</ac:parameter>
  <ac:rich-text-body>
    <p>This action cannot be undone.</p>
  </ac:rich-text-body>
</ac:structured-macro>
```

### Tip Macro
```xml
<ac:structured-macro ac:name="tip">
  <ac:parameter ac:name="title">Pro Tip</ac:parameter>
  <ac:rich-text-body>
    <p>Use keyboard shortcuts for faster editing.</p>
  </ac:rich-text-body>
</ac:structured-macro>
```

### Panel Macro
```xml
<ac:structured-macro ac:name="panel" ac:schema-version="1">
  <ac:parameter ac:name="title">Panel Title</ac:parameter>
  <ac:parameter ac:name="borderStyle">solid</ac:parameter>
  <ac:parameter ac:name="borderColor">#ccc</ac:parameter>
  <ac:parameter ac:name="titleBGColor">#F7D6C1</ac:parameter>
  <ac:parameter ac:name="titleColor">#000</ac:parameter>
  <ac:parameter ac:name="bgColor">#FFFFCE</ac:parameter>
  <ac:rich-text-body>
    <p>Panel content goes here.</p>
  </ac:rich-text-body>
</ac:structured-macro>
```

### Expand Macro (Collapsible)
```xml
<ac:structured-macro ac:name="expand">
  <ac:parameter ac:name="title">Click to expand</ac:parameter>
  <ac:rich-text-body>
    <p>Hidden content revealed on expand.</p>
  </ac:rich-text-body>
</ac:structured-macro>
```

### Table of Contents Macro
```xml
<ac:structured-macro ac:name="toc">
  <ac:parameter ac:name="maxLevel">3</ac:parameter>
  <ac:parameter ac:name="minLevel">1</ac:parameter>
  <ac:parameter ac:name="type">list</ac:parameter>
  <ac:parameter ac:name="style">square</ac:parameter>
  <ac:parameter ac:name="printable">true</ac:parameter>
</ac:structured-macro>
```

### Anchor Macro
```xml
<ac:structured-macro ac:name="anchor">
  <ac:parameter ac:name="">my-anchor-name</ac:parameter>
</ac:structured-macro>

<!-- Or using default-parameter -->
<ac:structured-macro ac:name="anchor">
  <ac:default-parameter>my-anchor-name</ac:default-parameter>
</ac:structured-macro>
```

### Excerpt Macro
```xml
<ac:structured-macro ac:name="excerpt">
  <ac:parameter ac:name="hidden">true</ac:parameter>
  <ac:parameter ac:name="atlassian-macro-output-type">BLOCK</ac:parameter>
  <ac:rich-text-body>
    <p>This is the <strong>reusable</strong> text.</p>
  </ac:rich-text-body>
</ac:structured-macro>
```

### Excerpt Include Macro
```xml
<ac:structured-macro ac:name="excerpt-include">
  <ac:parameter ac:name="">
    <ac:link>
      <ri:page ri:content-title="Source Page" ri:space-key="SPACEKEY" />
    </ac:link>
  </ac:parameter>
</ac:structured-macro>
```

### Include Page Macro
```xml
<ac:structured-macro ac:name="include">
  <ac:parameter ac:name="">
    <ac:link>
      <ri:page ri:content-title="Page to Include" ri:space-key="SPACEKEY" />
    </ac:link>
  </ac:parameter>
</ac:structured-macro>
```

### Children Display Macro
```xml
<ac:structured-macro ac:name="children">
  <ac:parameter ac:name="sort">title</ac:parameter>
  <ac:parameter ac:name="depth">2</ac:parameter>
  <ac:parameter ac:name="all">true</ac:parameter>
  <ac:parameter ac:name="reverse">false</ac:parameter>
</ac:structured-macro>
```

### Status Macro (Lozenge)
```xml
<ac:structured-macro ac:name="status">
  <ac:parameter ac:name="colour">Green</ac:parameter>
  <ac:parameter ac:name="title">Done</ac:parameter>
  <ac:parameter ac:name="subtle">true</ac:parameter>
</ac:structured-macro>
```

**Colours:** Green, Yellow, Red, Blue, Grey.

### Noformat Macro
```xml
<ac:structured-macro ac:name="noformat">
  <ac:parameter ac:name="nopanel">false</ac:parameter>
  <ac:plain-text-body><![CDATA[This is plain text
  with preserved spacing
    and no formatting applied.]]></ac:plain-text-body>
</ac:structured-macro>
```

### Section & Column Layout
```xml
<ac:structured-macro ac:name="section">
  <ac:parameter ac:name="border">true</ac:parameter>
  <ac:rich-text-body>
    <ac:structured-macro ac:name="column">
      <ac:parameter ac:name="width">50%</ac:parameter>
      <ac:rich-text-body>
        <p>Left column</p>
      </ac:rich-text-body>
    </ac:structured-macro>
    <ac:structured-macro ac:name="column">
      <ac:parameter ac:name="width">50%</ac:parameter>
      <ac:rich-text-body>
        <p>Right column</p>
      </ac:rich-text-body>
    </ac:structured-macro>
  </ac:rich-text-body>
</ac:structured-macro>
```

### JIRA Issues Macro
```xml
<ac:structured-macro ac:name="jira">
  <ac:parameter ac:name="key">PROJ-123</ac:parameter>
</ac:structured-macro>

<!-- JQL Query -->
<ac:structured-macro ac:name="jira">
  <ac:parameter ac:name="jqlQuery">project = PROJ AND status = "Open"</ac:parameter>
  <ac:parameter ac:name="columns">key,summary,status,assignee</ac:parameter>
  <ac:parameter ac:name="count">true</ac:parameter>
  <ac:parameter ac:name="serverId">SERVER_ID</ac:parameter>
</ac:structured-macro>
```

### User Profile Macro
```xml
<ac:structured-macro ac:name="profile">
  <ac:parameter ac:name="user">
    <ri:user ri:userkey="USER_KEY" />
  </ac:parameter>
</ac:structured-macro>
```

### Recently Updated Macro
```xml
<ac:structured-macro ac:name="recently-updated">
  <ac:parameter ac:name="spaces">SPACEKEY</ac:parameter>
  <ac:parameter ac:name="max">10</ac:parameter>
  <ac:parameter ac:name="types">page</ac:parameter>
</ac:structured-macro>
```

### Content by Label Macro
```xml
<ac:structured-macro ac:name="contentbylabel">
  <ac:parameter ac:name="cql">label = "my-label" and space = "SPACEKEY"</ac:parameter>
  <ac:parameter ac:name="max">20</ac:parameter>
  <ac:parameter ac:name="sort">modified</ac:parameter>
</ac:structured-macro>
```

## Task Lists

```xml
<ac:task-list>
  <ac:task>
    <ac:task-id>1</ac:task-id>
    <ac:task-status>incomplete</ac:task-status>
    <ac:task-body>
      <p>First task to complete</p>
    </ac:task-body>
  </ac:task>
  <ac:task>
    <ac:task-id>2</ac:task-id>
    <ac:task-status>complete</ac:task-status>
    <ac:task-body>
      <p>Completed task</p>
    </ac:task-body>
  </ac:task>
</ac:task-list>
```

**Task status values:** `incomplete`, `complete`.

## Emoticons

```xml
<ac:emoticon ac:name="smile" />
<ac:emoticon ac:name="sad" />
<ac:emoticon ac:name="cheeky" />
<ac:emoticon ac:name="laugh" />
<ac:emoticon ac:name="wink" />
<ac:emoticon ac:name="thumbs-up" />
<ac:emoticon ac:name="thumbs-down" />
<ac:emoticon ac:name="information" />
<ac:emoticon ac:name="tick" />
<ac:emoticon ac:name="cross" />
<ac:emoticon ac:name="warning" />
<ac:emoticon ac:name="plus" />
<ac:emoticon ac:name="minus" />
<ac:emoticon ac:name="question" />
<ac:emoticon ac:name="light-on" />
<ac:emoticon ac:name="light-off" />
<ac:emoticon ac:name="yellow-star" />
<ac:emoticon ac:name="red-star" />
<ac:emoticon ac:name="green-star" />
<ac:emoticon ac:name="blue-star" />
```

## Placeholder (Template)

```xml
<!-- Text placeholder - replaced when user types -->
<ac:placeholder>Enter your text here</ac:placeholder>

<!-- Mention placeholder - triggers user search -->
<ac:placeholder ac:type="mention">Mention a user</ac:placeholder>
```

## Resource Identifiers (ri:)

All `ri:` elements are used inside `ac:link` or `ac:image` to reference resources:

```xml
<!-- Page reference -->
<ri:page ri:content-title="Page Name" />
<ri:page ri:content-title="Page Name" ri:space-key="SPACEKEY" />
<ri:page ri:content-title="Page Name" ri:space-key="SPACEKEY" ri:version-at-save="3" />

<!-- Blog post reference -->
<ri:blog-post ri:content-title="Blog Title" ri:space-key="SPACEKEY" />

<!-- Attachment reference -->
<ri:attachment ri:filename="file.pdf" />
<ri:attachment ri:filename="file.pdf" ri:version-at-save="2">
  <ri:page ri:content-title="Page Name" ri:space-key="SPACEKEY" />
</ri:attachment>

<!-- URL reference (for external images) -->
<ri:url ri:value="https://example.com/image.png" />

<!-- User reference -->
<ri:user ri:userkey="USER_KEY" />
<ri:user ri:account-id="ACCOUNT_ID" />   <!-- Cloud -->
<ri:user ri:username="jsmith" />          <!-- Server/DC legacy -->

<!-- Space reference -->
<ri:space ri:space-key="SPACEKEY" />

<!-- Content Entity reference (by ID) -->
<ri:content-entity ri:content-id="123456" />

<!-- Shortcut reference -->
<ri:shortcut ri:key="shortcut-key" ri:parameter="value" />
```

## REST API — Complete Examples

### Create Page with Storage Format
```bash
curl -u user@example.com:API_TOKEN \
  -X POST \
  -H 'Content-Type: application/json' \
  'https://your-domain.atlassian.net/wiki/rest/api/content/' \
  -d '{
    "type": "page",
    "title": "My New Page",
    "space": {"key": "SPACEKEY"},
    "ancestors": [{"id": "PARENT_PAGE_ID"}],
    "body": {
      "storage": {
        "value": "<h1>Welcome</h1><p>This is a new page with <strong>formatted</strong> content.</p><ac:structured-macro ac:name=\"info\"><ac:parameter ac:name=\"title\">Note</ac:parameter><ac:rich-text-body><p>Important information here.</p></ac:rich-text-body></ac:structured-macro>",
        "representation": "storage"
      }
    }
  }'
```

### Create Page with Wiki Markup
```bash
curl -u user@example.com:API_TOKEN \
  -X POST \
  -H 'Content-Type: application/json' \
  'https://your-domain.atlassian.net/wiki/rest/api/content/' \
  -d '{
    "type": "page",
    "title": "Wiki Page",
    "space": {"key": "SPACEKEY"},
    "body": {
      "wiki": {
        "value": "h1. Welcome\n\nThis is a new page.\n\n{info:title=Note}Important information{info}",
        "representation": "wiki"
      }
    }
  }'
```

### Update Existing Page
```bash
curl -u user@example.com:API_TOKEN \
  -X PUT \
  -H 'Content-Type: application/json' \
  'https://your-domain.atlassian.net/wiki/rest/api/content/PAGE_ID' \
  -d '{
    "id": "PAGE_ID",
    "type": "page",
    "title": "Updated Page Title",
    "space": {"key": "SPACEKEY"},
    "version": {"number": 2},
    "body": {
      "storage": {
        "value": "<p>Updated content</p>",
        "representation": "storage"
      }
    }
  }'
```

### Get Page Content in Storage Format
```bash
curl -u user@example.com:API_TOKEN \
  'https://your-domain.atlassian.net/wiki/rest/api/content/PAGE_ID?expand=body.storage'
```

### Cloud API V2 — Create Page
```bash
curl -X POST \
  -H 'Authorization: Bearer ACCESS_TOKEN' \
  -H 'Content-Type: application/json' \
  'https://your-domain.atlassian.net/wiki/api/v2/pages' \
  -d '{
    "spaceId": "SPACE_ID",
    "status": "current",
    "title": "New Page V2",
    "parentId": "PARENT_PAGE_ID",
    "body": {
      "representation": "storage",
      "value": "<p>Content here</p>"
    }
  }'
```

## Full Page Example

```xml
<h1>Project Status Report</h1>

<ac:structured-macro ac:name="toc">
  <ac:parameter ac:name="maxLevel">2</ac:parameter>
</ac:structured-macro>

<h2>Overview</h2>
<p>Project Alpha is currently <ac:structured-macro ac:name="status">
  <ac:parameter ac:name="colour">Green</ac:parameter>
  <ac:parameter ac:name="title">On Track</ac:parameter>
</ac:structured-macro> for Q1 delivery.</p>

<ac:structured-macro ac:name="info">
  <ac:parameter ac:name="title">Last Updated</ac:parameter>
  <ac:rich-text-body>
    <p>This report was last updated on 2026-02-07.</p>
  </ac:rich-text-body>
</ac:structured-macro>

<h2>Tasks</h2>
<ac:task-list>
  <ac:task>
    <ac:task-id>1</ac:task-id>
    <ac:task-status>complete</ac:task-status>
    <ac:task-body><p>Design review completed</p></ac:task-body>
  </ac:task>
  <ac:task>
    <ac:task-id>2</ac:task-id>
    <ac:task-status>incomplete</ac:task-status>
    <ac:task-body><p>Implementation in progress</p></ac:task-body>
  </ac:task>
</ac:task-list>

<h2>Architecture</h2>
<ac:image ac:align="center" ac:width="800">
  <ri:attachment ri:filename="architecture-diagram.png" />
</ac:image>

<h2>Code Sample</h2>
<ac:structured-macro ac:name="code">
  <ac:parameter ac:name="language">python</ac:parameter>
  <ac:parameter ac:name="title">main.py</ac:parameter>
  <ac:parameter ac:name="linenumbers">true</ac:parameter>
  <ac:plain-text-body><![CDATA[def main():
    print("Hello, Confluence!")

if __name__ == "__main__":
    main()]]></ac:plain-text-body>
</ac:structured-macro>

<h2>Team</h2>
<table>
  <thead>
    <tr>
      <th>Role</th>
      <th>Member</th>
      <th>Status</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td>Lead</td>
      <td><ac:link><ri:user ri:userkey="USER_KEY_1" /></ac:link></td>
      <td><ac:structured-macro ac:name="status">
        <ac:parameter ac:name="colour">Green</ac:parameter>
        <ac:parameter ac:name="title">Active</ac:parameter>
      </ac:structured-macro></td>
    </tr>
    <tr>
      <td>Developer</td>
      <td><ac:link><ri:user ri:userkey="USER_KEY_2" /></ac:link></td>
      <td><ac:structured-macro ac:name="status">
        <ac:parameter ac:name="colour">Yellow</ac:parameter>
        <ac:parameter ac:name="title">On Leave</ac:parameter>
      </ac:structured-macro></td>
    </tr>
  </tbody>
</table>

<h2>Related Pages</h2>
<ul>
  <li><ac:link>
    <ri:page ri:content-title="Technical Specification" ri:space-key="PROJ" />
    <ac:link-body>Technical Specification</ac:link-body>
  </ac:link></li>
  <li><ac:link>
    <ri:page ri:content-title="Meeting Notes" ri:space-key="PROJ" />
    <ac:link-body>Meeting Notes</ac:link-body>
  </ac:link></li>
</ul>

<ac:structured-macro ac:name="expand">
  <ac:parameter ac:name="title">Revision History</ac:parameter>
  <ac:rich-text-body>
    <table>
      <tr><th>Date</th><th>Change</th></tr>
      <tr><td>2026-02-07</td><td>Initial report</td></tr>
    </table>
  </ac:rich-text-body>
</ac:structured-macro>
```
