from __future__ import annotations

from collections import deque
from html.parser import HTMLParser
from typing import Any

import httpx

from app.services.normalize import is_in_scope, join_url, normalize_url


class LinkParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.links: set[str] = set()
        self.forms: list[dict[str, Any]] = []
        self.scripts: set[str] = set()
        self._current_form: dict[str, Any] | None = None

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attrs_map = {key: value or "" for key, value in attrs}
        if tag == "a" and attrs_map.get("href"):
            self.links.add(attrs_map["href"])
        if tag == "script" and attrs_map.get("src"):
            self.scripts.add(attrs_map["src"])
        if tag == "form":
            self._current_form = {
                "action": attrs_map.get("action", ""),
                "method": attrs_map.get("method", "get").upper(),
                "inputs": [],
            }
            self.forms.append(self._current_form)
        if tag == "input" and self._current_form is not None:
            self._current_form["inputs"].append(
                {"name": attrs_map.get("name", ""), "type": attrs_map.get("type", "text")}
            )


async def crawl_site(
    client: httpx.AsyncClient,
    base_url: str,
    scope_rules: list[str],
    max_pages: int = 20,
) -> dict[str, Any]:
    queue = deque([normalize_url(base_url)])
    visited: set[str] = set()
    pages: list[dict[str, Any]] = []
    scripts: set[str] = set()
    forms: list[dict[str, Any]] = []

    while queue and len(visited) < max_pages:
        url = queue.popleft()
        if url in visited or not is_in_scope(url, base_url, scope_rules):
            continue
        response = await client.get(url)
        visited.add(url)
        body = response.text
        parser = LinkParser()
        parser.feed(body)
        scripts.update(join_url(url, src) for src in parser.scripts)
        for form in parser.forms:
            forms.append(
                {
                    **form,
                    "url": url,
                    "action": join_url(url, form["action"] or url),
                }
            )
        for link in sorted(parser.links):
            absolute = join_url(url, link)
            if absolute not in visited and is_in_scope(absolute, base_url, scope_rules):
                queue.append(absolute)
        pages.append({"url": url, "status_code": response.status_code, "body": body, "headers": dict(response.headers)})
    return {"pages": pages, "scripts": sorted(scripts), "forms": forms}
