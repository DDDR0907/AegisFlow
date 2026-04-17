from __future__ import annotations

from pydantic import BaseModel, Field, HttpUrl

from app.schemas.common import ORMBase, TimestampMixin


class TargetCreate(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    base_url: HttpUrl
    scope_rules: list[str] = Field(default_factory=list)
    rate_limit: int = Field(default=5, ge=1, le=50)
    auth_mode: str = Field(default="none")
    allowed_write_paths: list[str] = Field(default_factory=list)


class TargetRead(ORMBase, TimestampMixin):
    id: int
    name: str
    base_url: str
    scope_rules: list[str]
    rate_limit: int
    auth_mode: str
    allowed_write_paths: list[str]
