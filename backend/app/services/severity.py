from __future__ import annotations

from typing import Literal


Severity = Literal["Critical", "High", "Medium", "Low", "Info"]


def severity_rank(severity: Severity) -> int:
    order = {"Critical": 5, "High": 4, "Medium": 3, "Low": 2, "Info": 1}
    return order[severity]


def severity_from_score(score: int) -> Severity:
    if score >= 90:
        return "Critical"
    if score >= 70:
        return "High"
    if score >= 45:
        return "Medium"
    if score >= 20:
        return "Low"
    return "Info"
