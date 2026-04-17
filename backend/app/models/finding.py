from __future__ import annotations

from sqlalchemy import Boolean, Column, ForeignKey, Integer, JSON, String, Text
from sqlalchemy.orm import relationship

from app.db.session import Base


class Finding(Base):
    __tablename__ = "findings"

    id = Column(Integer, primary_key=True, index=True)
    scan_id = Column(Integer, ForeignKey("scans.id"), nullable=False, index=True)
    category = Column(String(100), nullable=False)
    severity = Column(String(20), nullable=False)
    title = Column(String(255), nullable=False)
    endpoint = Column(String(2048), nullable=False)
    evidence = Column(JSON, nullable=False, default=dict)
    remediation = Column(Text, nullable=False)
    impact = Column(Text, nullable=False, default="")
    retest = Column(Text, nullable=False, default="")
    tags = Column(JSON, nullable=False, default=list)
    false_positive = Column(Boolean, nullable=False, default=False)

    scan = relationship("Scan", back_populates="findings")
