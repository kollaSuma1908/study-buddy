import logging
import os
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import httpx
from mcp.server import MCPServer

# Logs go to stderr, never stdout (stdout is the MCP protocol channel).
logging.basicConfig(
    stream=sys.stderr,
    level=os.getenv("LOG_LEVEL", "INFO").upper(),
    format="%(asctime)s %(levelname)s [arxiv-notes] %(message)s",
)
log = logging.getLogger("arxiv-notes")

mcp = MCPServer("arxiv-notes")
ARXIV_API = "https://export.arxiv.org/api/query"  # base REST API
NAMESPACE_ATOM_URL = {"a": "http://www.w3.org/2005/Atom"}
NOTES_DIR = Path(__file__).resolve().parent.parent / "notes"


def fetch(params):
    """Call the arXiv API and return the parsed XML root."""
    log.info("arXiv request params=%s", params)
    response = httpx.get(ARXIV_API, params=params, timeout=40, follow_redirects=True)
    log.info("arXiv response status=%s url=%s bytes=%d",
             response.status_code, response.url, len(response.content))
    log.debug("RAW XML (first 800 chars):\n%s", response.text[:800])
    response.raise_for_status()
    return ET.fromstring(response.text)


def entry_to_dict(entry: ET.Element) -> dict:
    """Turn one Atom <entry> into a plain dict."""
    full_id = entry.findtext("a:id", default="", namespaces=NAMESPACE_ATOM_URL)
    result = {
        "arxiv_id": full_id.rsplit("/abs/", 1)[-1],
        "title": " ".join(entry.findtext("a:title", default="", namespaces=NAMESPACE_ATOM_URL).split()),
        "authors": [
            a.findtext("a:name", default="", namespaces=NAMESPACE_ATOM_URL)
            for a in entry.findall("a:author", NAMESPACE_ATOM_URL)
        ],
        "abstract": " ".join(entry.findtext("a:summary", default="", namespaces=NAMESPACE_ATOM_URL).split()),
        "link": full_id,
    }
    log.debug("parsed entry: id=%s title=%r authors=%d abstract_chars=%d",
              result["arxiv_id"], result["title"], len(result["authors"]), len(result["abstract"]))
    return result


@mcp.tool()
def search_arxiv(query: str, max_results: int = 5) -> list[dict]:
    """Search arXiv for papers. Returns arxiv_id, title and link for each result."""
    log.info("TOOL search_arxiv called: query=%r max_results=%s", query, max_results)
    root = fetch({"search_query": f"all:{query}", "start": 0, "max_results": max_results})
    entries = root.findall("a:entry", NAMESPACE_ATOM_URL)
    log.info("found %d <entry> elements in the XML", len(entries))
    results = []
    for entry in entries:
        d = entry_to_dict(entry)
        results.append({"arxiv_id": d["arxiv_id"], "title": d["title"], "link": d["link"]})
    log.info("TOOL search_arxiv returning: %s", [r["title"] for r in results])
    return results


@mcp.tool()
def get_paper_abstract(arxiv_id: str) -> dict:
    """Get title, authors and abstract for one arXiv paper, e.g. arxiv_id='1706.03762'."""
    log.info("TOOL get_paper_abstract called: arxiv_id=%r", arxiv_id)
    root = fetch({"id_list": arxiv_id})
    entries = root.findall("a:entry", NAMESPACE_ATOM_URL)
    log.info("found %d <entry> elements in the XML", len(entries))
    if not entries:
        return {"error": f"No paper found for id {arxiv_id}"}
    result = entry_to_dict(entries[0])
    log.info("TOOL get_paper_abstract returning: title=%r", result["title"])
    return result


@mcp.tool()
def save_note(title: str, content: str) -> str:
    """Save a markdown note in the notes folder. Returns the saved file path."""
    log.info("TOOL save_note called: title=%r content_chars=%d", title, len(content))
    NOTES_DIR.mkdir(exist_ok=True)
    safe = re.sub(r"[^a-zA-Z0-9_-]+", "-", title).strip("-").lower() or "note"
    path = NOTES_DIR / f"{safe}.md"
    path.write_text(f"# {title}\n\n{content}\n", encoding="utf-8")
    log.info("TOOL save_note wrote %s", path)
    return str(path)


if __name__ == "__main__":
    log.info("starting MCP server over stdio")
    mcp.run()