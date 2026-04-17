from __future__ import annotations

from pathlib import Path

from app.services.crypto import decrypt_text, encrypt_text
from app.services.crawler import LinkParser
from app.services.normalize import is_in_scope, normalize_url
from app.services.redaction import redact_object, redact_text
from app.services.severity import severity_from_score
from app.services.reporting import templates


def test_normalize_url() -> None:
    assert normalize_url("HTTPS://Example.com") == "https://example.com"


def test_scope_match() -> None:
    assert is_in_scope("https://example.com/admin/page", "https://example.com", ["/admin"])
    assert not is_in_scope("https://example.com/user", "https://example.com", ["/admin"])


def test_encrypt_roundtrip() -> None:
    value = encrypt_text('{"cookies": []}')
    assert decrypt_text(value) == '{"cookies": []}'


def test_crawler_parser_dedupes_links() -> None:
    parser = LinkParser()
    parser.feed('<a href="/a"></a><a href="/a"></a><script src="/app.js"></script>')
    assert parser.links == {"/a"}
    assert parser.scripts == {"/app.js"}


def test_redaction() -> None:
    payload = {"authorization": "Bearer secret", "nested": {"token": "abc"}}
    assert redact_object(payload)["authorization"] == "[REDACTED]"
    assert "[REDACTED]" in redact_text("Authorization: Bearer secret")


def test_severity_mapping() -> None:
    assert severity_from_score(95) == "Critical"
    assert severity_from_score(10) == "Info"


def test_report_template_exists() -> None:
    template = templates.get_template("report.html")
    assert template is not None
