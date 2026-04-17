from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field

from app.schemas.common import ORMBase, TimestampMixin
from app.schemas.finding import FindingRead


ScanProfile = Literal["Recon", "Safe Deep", "Authenticated Deep"]


class ScanCreate(BaseModel):
    target_id: int
    profile: ScanProfile
    locale: Literal["zh-CN", "en-US"] = Field(default="zh-CN")


class ScanRead(ORMBase, TimestampMixin):
    id: int
    target_id: int
    profile: str
    status: str
    artifact_path: str | None = None
    report_html_path: str | None = None
    report_pdf_path: str | None = None
    current_phase: str
    progress: int
    stats_json: dict
    error_message: str | None = None
    locale: str
    used_session: bool
    started_at: datetime | None = None
    finished_at: datetime | None = None


class ScanDetail(ScanRead):
    findings: list[FindingRead] = Field(default_factory=list)
