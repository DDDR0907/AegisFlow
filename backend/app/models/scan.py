from __future__ import annotations

from sqlalchemy import Boolean, Column, DateTime, ForeignKey, Integer, JSON, String, Text, func
from sqlalchemy.orm import relationship

from app.db.session import Base


class Scan(Base):
    __tablename__ = "scans"

    id = Column(Integer, primary_key=True, index=True)
    target_id = Column(Integer, ForeignKey("targets.id"), nullable=False, index=True)
    profile = Column(String(50), nullable=False)
    status = Column(String(30), nullable=False, default="queued")
    artifact_path = Column(String(2048), nullable=True)
    report_html_path = Column(String(2048), nullable=True)
    report_pdf_path = Column(String(2048), nullable=True)
    current_phase = Column(String(100), nullable=False, default="queued")
    progress = Column(Integer, nullable=False, default=0)
    stats_json = Column(JSON, nullable=False, default=dict)
    error_message = Column(Text, nullable=True)
    locale = Column(String(20), nullable=False, default="zh-CN")
    used_session = Column(Boolean, nullable=False, default=False)
    started_at = Column(DateTime(timezone=True), nullable=True)
    finished_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())

    target = relationship("Target", back_populates="scans")
    findings = relationship("Finding", back_populates="scan", cascade="all, delete-orphan")
