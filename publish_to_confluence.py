"""Publish a Markdown report as a Confluence Cloud page.

Preview only (sends nothing):
    python publish_to_confluence.py reports/executive_report_2026-12-13.md

Create the page, or update it if a page with the same title already exists:
    python publish_to_confluence.py reports/executive_report_2026-12-13.md --publish

Settings come from environment variables (see docs/setup_guide.md):
    CONFLUENCE_BASE_URL, CONFLUENCE_EMAIL, CONFLUENCE_SPACE_KEY,
    CONFLUENCE_PARENT_ID (optional), CONFLUENCE_API_TOKEN (asked for if unset)
"""

import argparse
import base64
import getpass
import html
import json
import os
from pathlib import Path
import re
import sys
import urllib.error
import urllib.parse
import urllib.request


def inline(text):
    """Escape text for Confluence, then apply **bold**."""
    safe = html.escape(text.replace("\\|", "|"), quote=False)
    return re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", safe)


def split_row(line):
    """Split a Markdown table row into cells, keeping escaped \\| characters."""
    return [cell.strip() for cell in re.split(r"(?<!\\)\|", line.strip())[1:-1]]


def markdown_to_storage(markdown):
    """Convert the Markdown this project writes into Confluence storage format.

    Handles headings, tables, bullet lists, paragraphs, bold and _italic_ lines.
    It is not a general Markdown converter.
    """
    output = []
    lines = markdown.splitlines()
    i = 0
    while i < len(lines):
        line = lines[i].rstrip()
        if not line:
            i += 1
        elif line.startswith("#"):
            level = len(line) - len(line.lstrip("#"))
            output.append(f"<h{level}>{inline(line[level:].strip())}</h{level}>")
            i += 1
        elif line.startswith("|"):
            block = []
            while i < len(lines) and lines[i].startswith("|"):
                block.append(lines[i])
                i += 1
            head = "".join(f"<th><p>{inline(c)}</p></th>" for c in split_row(block[0]))
            body = "".join(
                "<tr>" + "".join(f"<td><p>{inline(c)}</p></td>" for c in split_row(row)) + "</tr>"
                for row in block[2:]  # block[1] is the |---| divider
            )
            output.append(f"<table><tbody><tr>{head}</tr>{body}</tbody></table>")
        elif line.startswith("- "):
            items = []
            while i < len(lines) and lines[i].startswith("- "):
                items.append(f"<li><p>{inline(lines[i][2:].rstrip())}</p></li>")
                i += 1
            output.append("<ul>" + "".join(items) + "</ul>")
        elif line.startswith("_") and line.endswith("_"):
            output.append(f"<p><em>{inline(line[1:-1])}</em></p>")
            i += 1
        else:
            parts = []
            while i < len(lines) and lines[i].strip() and not lines[i].startswith(("#", "|", "- ")):
                parts.append(inline(lines[i].rstrip()))
                i += 1
            output.append("<p>" + "<br />".join(parts) + "</p>")
    return "".join(output)


def check_base_url(url):
    """Only ever send the token to an Atlassian address over HTTPS."""
    parsed = urllib.parse.urlparse(url)
    host = parsed.hostname or ""
    if parsed.scheme != "https" or not (host.endswith(".atlassian.net") or host == "api.atlassian.com"):
        sys.exit("Error: CONFLUENCE_BASE_URL must start with https:// and be an "
                 "atlassian.net or api.atlassian.com address.")
    return url.rstrip("/").removesuffix("/wiki")


class NoRedirect(urllib.request.HTTPRedirectHandler):
    """Refuse redirects so the token is never forwarded somewhere else."""

    def redirect_request(self, *args, **kwargs):
        return None


def make_requester(base_url, email, token):
    """Return a function that calls the Confluence REST API."""
    credentials = base64.b64encode(f"{email}:{token}".encode()).decode()
    opener = urllib.request.build_opener(NoRedirect)

    def request(method, path, params=None, body=None):
        url = base_url + path
        if params:
            url += "?" + urllib.parse.urlencode(params)
        req = urllib.request.Request(
            url,
            method=method,
            data=json.dumps(body).encode() if body else None,
            headers={
                "Authorization": f"Basic {credentials}",
                "Accept": "application/json",
                "Content-Type": "application/json",
            },
        )
        try:
            with opener.open(req, timeout=30) as response:
                return json.load(response)
        except urllib.error.HTTPError as error:
            hints = {401: "Check the email and API token.",
                     403: "Check the token's scopes and your space permissions.",
                     404: "Check the base URL, space key and parent page ID."}
            sys.exit(f"Error {error.code} from Confluence. {hints.get(error.code, error.reason)}")
        except urllib.error.URLError as error:
            sys.exit(f"Error: could not reach Confluence ({error.reason}).")

    return request


def publish(request, space_key, title, body, parent_id=None):
    """Create the page, or add a new version if the title already exists."""
    spaces = request("GET", "/wiki/api/v2/spaces", params={"keys": space_key})["results"]
    if not spaces:
        sys.exit(f"Error: no space with key {space_key!r} is visible to you.")
    space_id = spaces[0]["id"]
    content = {"representation": "storage", "value": body}

    found = request("GET", "/wiki/api/v2/pages",
                    params={"space-id": space_id, "title": title})["results"]
    if found:
        page_id = found[0]["id"]
        number = request("GET", f"/wiki/api/v2/pages/{page_id}")["version"]["number"]
        request("PUT", f"/wiki/api/v2/pages/{page_id}", body={
            "id": page_id, "status": "current", "title": title, "body": content,
            "version": {"number": number + 1, "message": "Updated by report script"},
        })
        return "updated", page_id

    page = {"spaceId": space_id, "status": "current", "title": title, "body": content}
    if parent_id:
        page["parentId"] = parent_id
    return "created", request("POST", "/wiki/api/v2/pages", body=page)["id"]


def main(argv=None):
    parser = argparse.ArgumentParser(description="Publish a Markdown report to Confluence.")
    parser.add_argument("report", help="path to the Markdown file")
    parser.add_argument("--title", help="page title (default: the first heading)")
    parser.add_argument("--publish", action="store_true", help="actually send it")
    args = parser.parse_args(argv)

    path = Path(args.report)
    if not path.exists():
        sys.exit(f"Error: {path} does not exist. Run: python executive_report.py")
    markdown = path.read_text(encoding="utf-8")
    heading = re.search(r"^# (.+)$", markdown, re.MULTILINE)
    title = args.title or (heading.group(1).strip() if heading else path.stem)
    # The page title already shows the first heading, so leave it out of the body.
    if heading and not args.title:
        markdown = markdown.replace(heading.group(0), "", 1)
    body = markdown_to_storage(markdown)

    if not args.publish:
        print(f"PREVIEW ONLY - nothing was sent.\nTitle: {title}\n")
        print(body)
        return

    needed = ["CONFLUENCE_BASE_URL", "CONFLUENCE_EMAIL", "CONFLUENCE_SPACE_KEY"]
    missing = [name for name in needed if not os.environ.get(name)]
    if missing:
        sys.exit(f"Error: set these environment variables first: {', '.join(missing)}")
    base_url = check_base_url(os.environ["CONFLUENCE_BASE_URL"])
    token = os.environ.get("CONFLUENCE_API_TOKEN") or getpass.getpass("Confluence API token: ")

    request = make_requester(base_url, os.environ["CONFLUENCE_EMAIL"], token)
    action, page_id = publish(request, os.environ["CONFLUENCE_SPACE_KEY"], title, body,
                              os.environ.get("CONFLUENCE_PARENT_ID"))
    print(f"Page {action}: '{title}' (page ID {page_id})")


if __name__ == "__main__":
    main()
