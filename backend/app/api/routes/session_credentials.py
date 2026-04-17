from __future__ import annotations

import json
from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.models.credential import Credential
from app.models.target import Target
from app.schemas.credential import CredentialRead, SessionCredentialCreate
from app.services.crypto import encrypt_text


router = APIRouter(tags=["credentials"])


@router.post("/targets/{target_id}/credentials/session", response_model=CredentialRead)
def save_session_credential(target_id: int, payload: SessionCredentialCreate, db: Session = Depends(get_db)) -> Credential:
    target = db.query(Target).filter(Target.id == target_id).first()
    if target is None:
        raise HTTPException(status_code=404, detail="Target not found")

    storage_state = payload.storage_state
    if payload.interactive and storage_state is None:
        try:
            from playwright.sync_api import sync_playwright
        except ImportError as exc:  # pragma: no cover - 依赖安装后才会触发真实路径
            raise HTTPException(
                status_code=500,
                detail="Playwright is not installed. Install backend/requirements-playwright.txt to enable interactive session recording.",
            ) from exc

        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(headless=False)
            context = browser.new_context()
            page = context.new_page()
            page.goto(str(payload.login_url or target.base_url))
            page.pause()
            storage_state = context.storage_state()
            browser.close()

    if storage_state is None:
        raise HTTPException(status_code=400, detail="storage_state is required when interactive is false")

    credential = Credential(
        target_id=target_id,
        type="playwright-session",
        label=payload.label,
        encrypted_blob=encrypt_text(json.dumps(storage_state, ensure_ascii=False)),
    )
    db.add(credential)
    db.commit()
    db.refresh(credential)
    return credential
