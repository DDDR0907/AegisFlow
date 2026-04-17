from __future__ import annotations

from pydantic import BaseModel, Field, HttpUrl

from app.schemas.common import ORMBase, TimestampMixin


class SessionCredentialCreate(BaseModel):
    label: str = Field(default="default", max_length=255)
    login_url: HttpUrl | None = None
    storage_state: dict | None = None
    interactive: bool = False


class CredentialRead(ORMBase, TimestampMixin):
    id: int
    target_id: int
    type: str
    label: str
