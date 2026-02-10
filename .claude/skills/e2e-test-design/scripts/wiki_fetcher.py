#!/usr/bin/env python3
"""Fetch Confluence wiki pages, download images, and cache locally.

Retrieves wiki page content (storage format XHTML), downloads image
attachments, converts to Markdown for readability, and caches versions
for diff-based change detection.

Requires: requests>=2.31.0, beautifulsoup4>=4.12.0, PyYAML>=6.0

Usage (Cloud — email + API token):
    python scripts/wiki_fetcher.py \
      --base-url https://domain.atlassian.net \
      --page-ids 12345 67890 \
      --auth-email user@domain.com \
      --auth-token API_TOKEN \
      --output-dir test-cases/

Usage (Data Center/Server — Personal Access Token):
    python scripts/wiki_fetcher.py \
      --base-url https://confluence.company.com \
      --page-ids 12345 67890 \
      --auth-pat YOUR_PERSONAL_ACCESS_TOKEN \
      --output-dir test-cases/
"""

import argparse
import base64
import os
import re
import sys
from datetime import datetime, timezone

import requests
import yaml
from bs4 import BeautifulSoup

# Add script directory to path for tc_utils imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from tc_utils import compute_hash


# --- Authentication ---


def make_auth_header(email, token):
    """Create Basic auth header using base64 encoding.

    IMPORTANT: Never use requests.auth.HTTPBasicAuth or curl -u with
    Atlassian API tokens — tokens contain =, +, / that break shell parsing.
    Always encode manually with base64.
    """
    credentials = f"{email}:{token}"
    encoded = base64.b64encode(credentials.encode("utf-8")).decode("utf-8")
    return {"Authorization": f"Basic {encoded}"}


def make_pat_header(token):
    """Create Bearer auth header for Personal Access Token (PAT).

    Used for Confluence Data Center / Server deployments that use PAT
    instead of email + API token (Cloud).
    """
    return {"Authorization": f"Bearer {token}"}


# --- Confluence API ---


def fetch_page(base_url, page_id, headers, version=None):
    """Fetch a Confluence page via V1 REST API.

    Args:
        base_url: Confluence base URL (e.g., https://domain.atlassian.net)
        page_id: Confluence page ID
        headers: Auth headers from make_auth_header()
        version: Optional specific version number to fetch

    Returns:
        dict with page data (id, title, version, space, body.storage, etc.)
        or None on error.
    """
    url = f"{base_url}/wiki/rest/api/content/{page_id}"
    params = {"expand": "body.storage,version,space,metadata.labels"}
    if version is not None:
        params["status"] = "historical"
        params["version"] = version

    try:
        resp = requests.get(url, headers=headers, params=params, timeout=30)
        resp.raise_for_status()
        return resp.json()
    except requests.RequestException as e:
        print(f"Error fetching page {page_id}: {e}", file=sys.stderr)
        return None


def fetch_page_versions(base_url, page_id, headers):
    """Fetch version history for a page via V2 API.

    Returns:
        list of version dicts (number, createdAt, message, etc.)
        or empty list on error.
    """
    url = f"{base_url}/wiki/api/v2/pages/{page_id}/versions"
    params = {"limit": 25, "sort": "-modified-date"}

    try:
        resp = requests.get(url, headers=headers, params=params, timeout=30)
        resp.raise_for_status()
        data = resp.json()
        return data.get("results", [])
    except requests.RequestException as e:
        print(f"Error fetching versions for page {page_id}: {e}", file=sys.stderr)
        return []


def list_image_attachments(base_url, page_id, headers):
    """List image attachments on a page via V2 API.

    Returns:
        list of attachment dicts with id, title, mediaType, downloadLink, etc.
    """
    url = f"{base_url}/wiki/api/v2/pages/{page_id}/attachments"
    params = {"limit": 100}
    all_attachments = []

    try:
        while url:
            resp = requests.get(url, headers=headers, params=params, timeout=30)
            resp.raise_for_status()
            data = resp.json()
            for att in data.get("results", []):
                media_type = att.get("mediaType", "")
                if media_type.startswith("image/"):
                    all_attachments.append(att)
            # Pagination
            next_link = data.get("_links", {}).get("next")
            if next_link:
                url = f"{base_url}{next_link}" if next_link.startswith("/") else next_link
                params = {}  # params are in the next URL already
            else:
                url = None
    except requests.RequestException as e:
        print(f"Error listing attachments for page {page_id}: {e}", file=sys.stderr)

    return all_attachments


def download_attachment(base_url, download_path, headers, output_path):
    """Download a binary attachment file.

    Args:
        base_url: Confluence base URL
        download_path: Relative download path from attachment metadata
        headers: Auth headers
        output_path: Local file path to save to

    Returns:
        True if successful, False otherwise.

    Note:
        Uses PreparedRequest to preserve URL encoding in the path.
        Confluence attachments can have filenames starting with '?code='
        (from external paste tools like Lark/Feishu). Without PreparedRequest,
        Python requests decodes %3F back to '?', turning the filename into
        a query parameter, which causes 404 errors.
    """
    # download_path may be relative (/wiki/...) or absolute
    if download_path.startswith("http"):
        url = download_path
    else:
        url = f"{base_url}{download_path}"

    try:
        # Use PreparedRequest to prevent requests from re-encoding the URL.
        # This preserves %3F in the path so it stays as part of the filename
        # instead of being decoded to '?' (query parameter separator).
        session = requests.Session()
        req = requests.Request("GET", url, headers=headers)
        prepared = req.prepare()
        # Force the exact URL to prevent re-encoding
        prepared.url = url
        resp = session.send(prepared, timeout=60, stream=True)
        resp.raise_for_status()
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        with open(output_path, "wb") as f:
            for chunk in resp.iter_content(chunk_size=8192):
                f.write(chunk)
        return True
    except (requests.RequestException, OSError) as e:
        print(f"Error downloading {download_path}: {e}", file=sys.stderr)
        return False


def download_page_images(base_url, page_id, headers, assets_dir):
    """Download all image attachments for a page.

    Args:
        base_url: Confluence base URL
        page_id: Page ID
        headers: Auth headers
        assets_dir: Base assets directory (e.g., test-cases/_assets)

    Returns:
        list of dicts: {path, original_url, filename, description}
    """
    attachments = list_image_attachments(base_url, page_id, headers)
    downloaded = []
    page_assets_dir = os.path.join(assets_dir, str(page_id))

    for att in attachments:
        original_filename = att.get("title", "image")
        att_id = att.get("id", "unknown")
        download_link = att.get("downloadLink", "")
        if not download_link:
            # Try V1 style link
            download_link = f"/wiki/rest/api/content/{page_id}/child/attachment/{att_id}/download"

        # Use attachment ID as filename when original starts with '?' or
        # contains characters that are problematic for file paths.
        # This handles attachments from external paste tools (Lark/Feishu)
        # where filename is '?code=<token>'.
        media_type = att.get("mediaType", "image/png")
        ext = media_type.split("/")[-1] if "/" in media_type else "png"
        if ext == "jpeg":
            ext = "jpg"
        if original_filename.startswith("?") or "/" in original_filename:
            safe_filename = f"{att_id}.{ext}"
        else:
            safe_filename = original_filename

        # Prepend /wiki if download_link is relative without it
        if download_link.startswith("/download/"):
            download_link = f"/wiki{download_link}"

        output_path = os.path.join(page_assets_dir, safe_filename)
        original_url = f"{base_url}{download_link}" if not download_link.startswith("http") else download_link

        if download_attachment(base_url, download_link, headers, output_path):
            rel_path = f"_assets/{page_id}/{safe_filename}"
            downloaded.append({
                "path": rel_path,
                "original_url": original_url,
                "filename": safe_filename,
                "original_title": original_filename,
                "description": f"Attachment: {safe_filename}",
            })
            print(f"  Downloaded: {safe_filename}", file=sys.stderr)
        else:
            print(f"  Failed: {safe_filename} (original: {original_filename})", file=sys.stderr)

    return downloaded


# --- Content Parsing ---


def extract_image_refs(storage_html):
    """Extract image references from Confluence storage format XHTML.

    Handles both:
    - <ac:image> tags (Confluence native)
    - <img> tags (standard HTML embedded in storage)

    Returns:
        list of dicts: {type, filename, src}
    """
    soup = BeautifulSoup(storage_html, "html.parser")
    refs = []

    # Confluence native images: <ac:image><ri:attachment ri:filename="..."/></ac:image>
    for ac_image in soup.find_all("ac:image"):
        ri_att = ac_image.find("ri:attachment")
        if ri_att:
            filename = ri_att.get("ri:filename", "")
            if filename:
                refs.append({
                    "type": "ac:image",
                    "filename": filename,
                    "src": filename,
                })
        # External image: <ac:image><ri:url ri:value="..."/></ac:image>
        ri_url = ac_image.find("ri:url")
        if ri_url:
            url = ri_url.get("ri:value", "")
            if url:
                refs.append({
                    "type": "ac:image-url",
                    "filename": url.split("/")[-1],
                    "src": url,
                })

    # Standard img tags
    for img in soup.find_all("img"):
        src = img.get("src", "")
        if src:
            refs.append({
                "type": "img",
                "filename": src.split("/")[-1],
                "src": src,
            })

    return refs


def convert_storage_to_markdown(storage_html):
    """Convert Confluence storage format (XHTML) to readable Markdown.

    Handles: headings, paragraphs, lists, tables, code blocks, macros,
    inline formatting, links, and images.

    Keeps full content — does not strip or summarize.

    Args:
        storage_html: Confluence storage format XHTML string

    Returns:
        Markdown string
    """
    if not storage_html or not storage_html.strip():
        return ""

    soup = BeautifulSoup(storage_html, "html.parser")
    return _convert_element(soup).strip()


def _convert_element(element):
    """Recursively convert a BeautifulSoup element to Markdown."""
    if element is None:
        return ""

    if isinstance(element, str):
        return element

    # Check if this is a NavigableString
    if hasattr(element, "name") and element.name is None:
        return str(element)

    tag = element.name
    if tag is None:
        # Process children
        return "".join(_convert_element(child) for child in element.children)

    # --- Block elements ---

    # Headings
    if tag in ("h1", "h2", "h3", "h4", "h5", "h6"):
        level = int(tag[1])
        text = _get_text_content(element).strip()
        return f"\n\n{'#' * level} {text}\n\n"

    # Paragraphs
    if tag == "p":
        content = "".join(_convert_element(child) for child in element.children).strip()
        if content:
            return f"\n\n{content}\n\n"
        return ""

    # Line break
    if tag == "br":
        return "  \n"

    # Horizontal rule
    if tag == "hr":
        return "\n\n---\n\n"

    # Unordered list
    if tag == "ul":
        items = []
        for li in element.find_all("li", recursive=False):
            text = _get_text_content(li).strip()
            items.append(f"- {text}")
        return "\n" + "\n".join(items) + "\n"

    # Ordered list
    if tag == "ol":
        items = []
        for i, li in enumerate(element.find_all("li", recursive=False), 1):
            text = _get_text_content(li).strip()
            items.append(f"{i}. {text}")
        return "\n" + "\n".join(items) + "\n"

    # List item (handled by ul/ol above, but just in case)
    if tag == "li":
        return _get_text_content(element).strip()

    # Table
    if tag == "table":
        return _convert_table(element)

    # Preformatted / code blocks
    if tag == "pre":
        code = _get_text_content(element)
        return f"\n\n```\n{code}\n```\n\n"

    # --- Inline elements ---

    if tag == "strong" or tag == "b":
        text = "".join(_convert_element(child) for child in element.children)
        return f"**{text}**"

    if tag == "em" or tag == "i":
        text = "".join(_convert_element(child) for child in element.children)
        return f"*{text}*"

    if tag == "code":
        text = _get_text_content(element)
        return f"`{text}`"

    if tag == "u":
        text = "".join(_convert_element(child) for child in element.children)
        return text  # Markdown doesn't have underline, just pass through

    if tag == "del" or tag == "s":
        text = "".join(_convert_element(child) for child in element.children)
        return f"~~{text}~~"

    if tag == "a":
        href = element.get("href", "")
        text = _get_text_content(element).strip()
        if href:
            return f"[{text}]({href})"
        return text

    # --- Confluence-specific elements ---

    # ac:structured-macro
    if tag == "ac:structured-macro":
        return _convert_macro(element)

    # ac:link (Confluence internal links)
    if tag == "ac:link":
        page = element.find("ri:page")
        if page:
            title = page.get("ri:content-title", "")
            return f"[{title}]"
        return _get_text_content(element)

    # ac:image
    if tag == "ac:image":
        ri_att = element.find("ri:attachment")
        if ri_att:
            filename = ri_att.get("ri:filename", "image")
            return f"![{filename}]({filename})"
        ri_url = element.find("ri:url")
        if ri_url:
            url = ri_url.get("ri:value", "")
            return f"![image]({url})"
        return ""

    # --- Default: recurse into children ---
    return "".join(_convert_element(child) for child in element.children)


def _convert_table(table_element):
    """Convert an HTML table to Markdown table format."""
    rows = []
    for tr in table_element.find_all("tr"):
        cells = []
        is_header = False
        for cell in tr.find_all(["th", "td"]):
            if cell.name == "th":
                is_header = True
            text = _get_text_content(cell).strip().replace("|", "\\|")
            cells.append(text)
        if cells:
            rows.append((cells, is_header))

    if not rows:
        return ""

    lines = []
    # First row
    first_cells, first_is_header = rows[0]
    lines.append("| " + " | ".join(first_cells) + " |")
    # Separator (always add after first row)
    lines.append("| " + " | ".join(["---"] * len(first_cells)) + " |")
    # Remaining rows
    for cells, _ in rows[1:]:
        # Pad or trim to match header column count
        while len(cells) < len(first_cells):
            cells.append("")
        lines.append("| " + " | ".join(cells[:len(first_cells)]) + " |")

    return "\n\n" + "\n".join(lines) + "\n\n"


def _convert_macro(macro_element):
    """Convert Confluence structured macro to Markdown equivalent."""
    macro_name = macro_element.get("ac:name", "")

    # Code block macro
    if macro_name == "code":
        language_param = macro_element.find("ac:parameter", {"ac:name": "language"})
        lang = language_param.string if language_param and language_param.string else ""
        body = macro_element.find("ac:plain-text-body")
        code = body.string if body and body.string else ""
        return f"\n\n```{lang}\n{code}\n```\n\n"

    # Info, note, warning, tip panels
    if macro_name in ("info", "note", "warning", "tip"):
        body = macro_element.find("ac:rich-text-body")
        content = _get_text_content(body) if body else ""
        label = macro_name.upper()
        return f"\n\n> **{label}:** {content.strip()}\n\n"

    # Panel macro
    if macro_name == "panel":
        title_param = macro_element.find("ac:parameter", {"ac:name": "title"})
        title = title_param.string if title_param and title_param.string else ""
        body = macro_element.find("ac:rich-text-body")
        content = _get_text_content(body) if body else ""
        if title:
            return f"\n\n> **{title}**\n> {content.strip()}\n\n"
        return f"\n\n> {content.strip()}\n\n"

    # Expand macro (collapsible)
    if macro_name == "expand":
        title_param = macro_element.find("ac:parameter", {"ac:name": "title"})
        title = title_param.string if title_param and title_param.string else "Details"
        body = macro_element.find("ac:rich-text-body")
        content = _get_text_content(body) if body else ""
        return f"\n\n<details>\n<summary>{title}</summary>\n\n{content.strip()}\n\n</details>\n\n"

    # Table of contents
    if macro_name == "toc":
        return "\n\n[Table of Contents]\n\n"

    # Status macro
    if macro_name == "status":
        title_param = macro_element.find("ac:parameter", {"ac:name": "title"})
        colour_param = macro_element.find("ac:parameter", {"ac:name": "colour"})
        title = title_param.string if title_param and title_param.string else ""
        return f"[{title}]"

    # Default: extract text content from any body
    body = macro_element.find("ac:rich-text-body") or macro_element.find("ac:plain-text-body")
    if body:
        content = _get_text_content(body)
        return f"\n\n{content.strip()}\n\n"

    return ""


def _get_text_content(element):
    """Get all text content from an element, recursively."""
    if element is None:
        return ""
    return element.get_text(separator=" ", strip=False)


# --- Caching ---


def cache_page(page_data, markdown_content, cache_dir):
    """Cache a fetched wiki page locally.

    Creates:
        {cache_dir}/{page_id}/v{N}.html  — raw storage format
        {cache_dir}/{page_id}/v{N}.md    — converted Markdown
        {cache_dir}/{page_id}/meta.yaml  — version tracking metadata

    Args:
        page_data: Raw API response dict from fetch_page()
        markdown_content: Converted Markdown string
        cache_dir: Base cache directory (e.g., test-cases/_wiki-cache)

    Returns:
        dict with cache metadata or None on error.
    """
    if not page_data:
        return None

    page_id = str(page_data.get("id", ""))
    version_num = page_data.get("version", {}).get("number", 1)
    title = page_data.get("title", "")
    space_key = page_data.get("space", {}).get("key", "")
    storage_html = page_data.get("body", {}).get("storage", {}).get("value", "")

    page_cache_dir = os.path.join(cache_dir, page_id)
    os.makedirs(page_cache_dir, exist_ok=True)

    # Write raw HTML
    html_path = os.path.join(page_cache_dir, f"v{version_num}.html")
    with open(html_path, "w", encoding="utf-8") as f:
        f.write(storage_html)

    # Write Markdown
    md_path = os.path.join(page_cache_dir, f"v{version_num}.md")
    with open(md_path, "w", encoding="utf-8") as f:
        f.write(markdown_content)

    # Update meta.yaml
    meta_path = os.path.join(page_cache_dir, "meta.yaml")
    meta = _load_yaml_safe(meta_path) or {}

    meta["page_id"] = page_id
    meta["title"] = title
    meta["space_key"] = space_key
    meta["latest_version"] = version_num
    meta["content_hash"] = compute_hash(storage_html, length=16)

    if "versions" not in meta:
        meta["versions"] = []

    # Add version entry if not already present
    version_entry = {
        "number": version_num,
        "fetched_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "content_hash": compute_hash(storage_html, length=16),
    }
    existing_nums = [v.get("number") for v in meta["versions"]]
    if version_num not in existing_nums:
        meta["versions"].append(version_entry)
        meta["versions"].sort(key=lambda v: v.get("number", 0))

    _write_yaml_safe(meta_path, meta)

    print(f"  Cached page {page_id} v{version_num}: {title}", file=sys.stderr)
    return meta


def update_wiki_sources_tracking(tracking_file, page_data, linked_test_cases=None):
    """Update _wiki-sources.yaml with page tracking info.

    Args:
        tracking_file: Path to _wiki-sources.yaml
        page_data: Raw API response dict
        linked_test_cases: Optional list of test case IDs linked to this page
    """
    if not page_data:
        return

    page_id = str(page_data.get("id", ""))
    version_num = page_data.get("version", {}).get("number", 1)
    title = page_data.get("title", "")
    space_key = page_data.get("space", {}).get("key", "")

    tracking = _load_yaml_safe(tracking_file) or {"pages": {}}
    if "pages" not in tracking:
        tracking["pages"] = {}

    tracking["pages"][page_id] = {
        "title": title,
        "space_key": space_key,
        "tracked_version": version_num,
        "last_fetched": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "linked_test_cases": linked_test_cases or [],
    }

    tracking["updated_at"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    _write_yaml_safe(tracking_file, tracking)


# --- YAML helpers (local, avoid circular import) ---


def _load_yaml_safe(path):
    """Load YAML file, returns None if missing."""
    if not os.path.isfile(path):
        return None
    with open(path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f.read())


def _write_yaml_safe(path, data):
    """Write data to YAML file."""
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(yaml.dump(data, default_flow_style=False, sort_keys=False, allow_unicode=True))


# --- CLI ---


def main():
    parser = argparse.ArgumentParser(
        description="Fetch Confluence wiki pages, download images, and cache locally."
    )
    parser.add_argument(
        "--base-url",
        required=True,
        help="Confluence base URL (e.g., https://domain.atlassian.net)",
    )
    parser.add_argument(
        "--page-ids",
        nargs="+",
        required=True,
        help="One or more Confluence page IDs to fetch",
    )

    # Auth options: PAT (Data Center/Server) or email+token (Cloud)
    auth_group = parser.add_mutually_exclusive_group(required=True)
    auth_group.add_argument(
        "--auth-pat",
        default=None,
        help="Personal Access Token for Confluence Data Center/Server",
    )
    auth_group.add_argument(
        "--auth-email",
        default=None,
        help="Atlassian account email for Cloud authentication (requires --auth-token)",
    )
    parser.add_argument(
        "--auth-token",
        default=None,
        help="Atlassian API token (required with --auth-email)",
    )
    parser.add_argument(
        "--output-dir",
        default="test-cases",
        help="Output directory for cached wiki content (default: test-cases)",
    )
    parser.add_argument(
        "--skip-images",
        action="store_true",
        help="Skip downloading image attachments",
    )

    args = parser.parse_args()

    # Build auth headers
    if args.auth_pat:
        headers = make_pat_header(args.auth_pat)
    else:
        if not args.auth_token:
            parser.error("--auth-token is required when using --auth-email")
        headers = make_auth_header(args.auth_email, args.auth_token)
    headers["Accept"] = "application/json"

    cache_dir = os.path.join(args.output_dir, "_wiki-cache")
    assets_dir = os.path.join(args.output_dir, "_assets")
    tracking_file = os.path.join(args.output_dir, "_wiki-sources.yaml")

    print(f"Fetching {len(args.page_ids)} wiki pages...", file=sys.stderr)

    for page_id in args.page_ids:
        print(f"\n--- Page {page_id} ---", file=sys.stderr)

        # Fetch page
        page_data = fetch_page(args.base_url, page_id, headers)
        if not page_data:
            print(f"  SKIPPED: Could not fetch page {page_id}", file=sys.stderr)
            continue

        title = page_data.get("title", "Unknown")
        version = page_data.get("version", {}).get("number", 0)
        print(f"  Title: {title} (v{version})", file=sys.stderr)

        # Convert to Markdown
        storage_html = page_data.get("body", {}).get("storage", {}).get("value", "")
        markdown = convert_storage_to_markdown(storage_html)

        # Cache page
        cache_page(page_data, markdown, cache_dir)

        # Download images
        if not args.skip_images:
            images = download_page_images(args.base_url, page_id, headers, assets_dir)
            print(f"  Images downloaded: {len(images)}", file=sys.stderr)

        # Update tracking
        update_wiki_sources_tracking(tracking_file, page_data)

    print(f"\nDone. Cache: {cache_dir}, Assets: {assets_dir}", file=sys.stderr)


if __name__ == "__main__":
    main()
