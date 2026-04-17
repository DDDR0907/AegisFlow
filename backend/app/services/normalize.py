from __future__ import annotations

from urllib.parse import urljoin, urlparse, urlunparse


def normalize_url(url: str) -> str:
    parsed = urlparse(url.strip())
    scheme = parsed.scheme.lower() or "https"
    netloc = parsed.netloc.lower()
    path = parsed.path or "/"
    normalized = parsed._replace(scheme=scheme, netloc=netloc, path=path, fragment="")
    return urlunparse(normalized).rstrip("/") if path == "/" else urlunparse(normalized)


def join_url(base_url: str, value: str) -> str:
    return normalize_url(urljoin(base_url, value))


def is_in_scope(url: str, base_url: str, scope_rules: list[str]) -> bool:
    candidate = urlparse(normalize_url(url))
    base = urlparse(normalize_url(base_url))
    if candidate.netloc != base.netloc:
        return False
    candidate_path = candidate.path or "/"
    if not scope_rules:
        return candidate_path.startswith(base.path or "/")
    return any(candidate_path.startswith(rule) for rule in scope_rules)
