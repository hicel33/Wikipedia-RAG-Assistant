"""Fetch article text from English Wikipedia using stdlib only."""

from __future__ import annotations

import json
import logging
import re
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass
from html.parser import HTMLParser

log = logging.getLogger(__name__)

API = "https://en.wikipedia.org/w/api.php"


@dataclass(frozen=True)
class WikiPage:
    title: str
    page_id: int
    extract: str
    canonical_url: str


def _http_get_json(url: str, timeout: float = 60.0) -> dict:
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "WikipediaRAGAssistant/0.1 (educational; local RAG)"},
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        body = resp.read().decode("utf-8", errors="replace")
    return json.loads(body)


class _WikiHTMLParser(HTMLParser):
    """Strip tags to plain text; skip script/style/reference superscripts."""

    _SKIP_TAGS = frozenset({"script", "style", "sup"})

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self._parts: list[str] = []
        self._skip = 0

    def handle_starttag(self, tag: str, attrs) -> None:
        if tag in self._SKIP_TAGS:
            self._skip += 1
            return
        if tag in {"p", "br", "li", "tr", "h2", "h3", "h4", "h5"}:
            self._parts.append("\n")

    def handle_endtag(self, tag: str) -> None:
        if tag in self._SKIP_TAGS and self._skip:
            self._skip -= 1
        elif tag in {"p", "li", "h2", "h3", "h4", "h5"}:
            self._parts.append("\n")

    def handle_data(self, data: str) -> None:
        if self._skip == 0:
            self._parts.append(data)

    def text(self) -> str:
        raw = "".join(self._parts)
        raw = re.sub(r"[ \t\r\f\v]+", " ", raw)
        raw = re.sub(r"\n{3,}", "\n\n", raw)
        return raw.strip()


def _html_to_text(html: str) -> str:
    parser = _WikiHTMLParser()
    parser.feed(html)
    parser.close()
    return parser.text()


def fetch_extract(title: str) -> WikiPage:
    """
    Load full article body as plain text via action=parse (HTML stripped with html.parser).
    """
    params = {
        "action": "parse",
        "format": "json",
        "formatversion": 2,
        "page": title,
        "prop": "text",
        "redirects": "1",
    }
    url = API + "?" + urllib.parse.urlencode(params)
    try:
        data = _http_get_json(url)
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"HTTP error fetching {title!r}: {e}") from e
    except urllib.error.URLError as e:
        raise RuntimeError(f"Network error fetching {title!r}: {e}") from e

    if data.get("error"):
        err = data["error"].get("info", data["error"])
        raise RuntimeError(f"Wikipedia API error for {title!r}: {err}")

    parse = data.get("parse") or {}
    resolved_title = str(parse.get("title") or title)
    page_id = int(parse["pageid"])
    html = str(parse.get("text") or "")
    text = _html_to_text(html)
    safe = resolved_title.replace(" ", "_")
    canonical_url = f"https://en.wikipedia.org/wiki/{urllib.parse.quote(safe)}"
    return WikiPage(title=resolved_title, page_id=page_id, extract=text, canonical_url=canonical_url)
