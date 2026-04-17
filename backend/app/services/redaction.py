from __future__ import annotations

import re
from typing import Any


SENSITIVE_PATTERNS = [
    (re.compile(r"(?i)(authorization:\s*)(.+)"), r"\1[REDACTED]"),
    (re.compile(r"(?i)(set-cookie:\s*)(.+)"), r"\1[REDACTED]"),
    (re.compile(r"(?i)(token=)([^&\s]+)"), r"\1[REDACTED]"),
    (re.compile(r"(?i)(password=)([^&\s]+)"), r"\1[REDACTED]"),
]

SENSITIVE_KEYS = {"token", "authorization", "cookie", "set-cookie", "password", "secret"}


def redact_text(value: str) -> str:
    redacted = value
    for pattern, replacement in SENSITIVE_PATTERNS:
        redacted = pattern.sub(replacement, redacted)
    return redacted


def redact_object(payload: Any) -> Any:
    if isinstance(payload, dict):
        result = {}
        for key, value in payload.items():
            if key.lower() in SENSITIVE_KEYS:
                result[key] = "[REDACTED]"
            else:
                result[key] = redact_object(value)
        return result
    if isinstance(payload, list):
        return [redact_object(item) for item in payload]
    if isinstance(payload, str):
        return redact_text(payload)
    return payload
