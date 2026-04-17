from __future__ import annotations

from sqlalchemy import Column, DateTime, Integer, JSON, String, func
from sqlalchemy.orm import relationship

from app.db.session import Base


class Target(Base):
    __tablename__ = "targets"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    base_url = Column(String(2048), nullable=False, unique=True)
    scope_rules = Column(JSON, nullable=False, default=list)
    rate_limit = Column(Integer, nullable=False, default=5)
    auth_mode = Column(String(50), nullable=False, default="none")
    allowed_write_paths = Column(JSON, nullable=False, default=list)
    created_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())

    credentials = relationship("Credential", back_populates="target", cascade="all, delete-orphan")
    scans = relationship("Scan", back_populates="target", cascade="all, delete-orphan")
