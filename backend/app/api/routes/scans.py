from __future__ import annotations

import asyncio

from fastapi import APIRouter, Depends, HTTPException, WebSocket, WebSocketDisconnect
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.core.config import settings
from app.models.credential import Credential
from app.models.scan import Scan
from app.models.target import Target
from app.schemas.scan import ScanCreate, ScanDetail, ScanRead
from app.workers.scan_worker import launch_scan


router = APIRouter(tags=["scans"])


@router.post("/scans", response_model=ScanRead)
def create_scan(payload: ScanCreate, db: Session = Depends(get_db)) -> Scan:
    target = db.query(Target).filter(Target.id == payload.target_id).first()
    if target is None:
        raise HTTPException(status_code=404, detail="Target not found")
    if payload.profile == "Authenticated Deep":
        credential = db.query(Credential).filter(Credential.target_id == target.id).first()
        if credential is None:
            raise HTTPException(status_code=400, detail="Authenticated Deep requires a saved session")
    scan = Scan(target_id=payload.target_id, profile=payload.profile, status="queued", locale=payload.locale)
    db.add(scan)
    db.commit()
    db.refresh(scan)
    launch_scan(scan.id, inline=settings.inline_jobs)
    db.refresh(scan)
    return scan


@router.get("/scans/{scan_id}", response_model=ScanDetail)
def get_scan(scan_id: int, db: Session = Depends(get_db)) -> Scan:
    scan = db.query(Scan).filter(Scan.id == scan_id).first()
    if scan is None:
        raise HTTPException(status_code=404, detail="Scan not found")
    return scan


@router.websocket("/scans/{scan_id}/stream")
async def scan_stream(websocket: WebSocket, scan_id: int) -> None:
    await websocket.accept()
    try:
        while True:
            db = next(get_db())
            try:
                scan = db.query(Scan).filter(Scan.id == scan_id).first()
                if scan is None:
                    await websocket.send_json({"status": "not-found"})
                    return
                await websocket.send_json(
                    {
                        "id": scan.id,
                        "status": scan.status,
                        "phase": scan.current_phase,
                        "progress": scan.progress,
                        "stats": scan.stats_json,
                        "error_message": scan.error_message,
                    }
                )
                if scan.status in {"completed", "failed"}:
                    return
            finally:
                db.close()
            await asyncio.sleep(1)
    except WebSocketDisconnect:
        return
