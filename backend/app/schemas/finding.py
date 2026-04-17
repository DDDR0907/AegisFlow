from __future__ import annotations

from pydantic import BaseModel

from app.schemas.common import ORMBase


class FindingRead(ORMBase):
    id: int
    scan_id: int
    category: str
    severity: str
    title: str
    endpoint: str
    evidence: dict
    remediation: str
    impact: str
    retest: str
    tags: list[dict]
    false_positive: bool


class FalsePositiveUpdate(BaseModel):
    false_positive: bool
