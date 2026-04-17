from __future__ import annotations

from pathlib import Path
from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


ROOT_DIR = Path(__file__).resolve().parents[2]
PROJECT_DIR = ROOT_DIR.parent
DATA_DIR = PROJECT_DIR / "data"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = "Authorized Web Security Scanner"
    database_url: str = f"sqlite:///{(DATA_DIR / 'scanner.db').as_posix()}"
    encryption_key: str = Field(
        default="change-me-before-production-change-me-before-prod-32",
        description="用于会话材料加密的对称密钥。",
    )
    cors_origins: list[str] = ["http://localhost:5173", "http://127.0.0.1:5173"]
    request_timeout_seconds: float = 12.0
    user_agent: str = "Authorized-Web-Scanner/0.1"
    default_locale: Literal["zh-CN", "en-US"] = "zh-CN"
    reports_dir: Path = DATA_DIR / "reports"
    scans_dir: Path = DATA_DIR / "scans"
    inline_jobs: bool = False


settings = Settings()
settings.reports_dir.mkdir(parents=True, exist_ok=True)
settings.scans_dir.mkdir(parents=True, exist_ok=True)
