from __future__ import annotations

import asyncio
import multiprocessing
from datetime import datetime, timezone

from app.db.session import SessionLocal
from app.models.scan import Scan
from app.services.reporting import render_html_report, render_pdf_report
from app.services.scanner import execute_scan


def _run_scan(scan_id: int) -> None:
    db = SessionLocal()
    try:
        scan = db.query(Scan).filter(Scan.id == scan_id).first()
        if scan is None:
            raise RuntimeError(f"Scan {scan_id} not found")
        asyncio.run(execute_scan(db, scan))
        render_html_report(db, scan)
        render_pdf_report(db, scan)
        scan.status = "completed"
        scan.current_phase = "completed"
        scan.progress = 100
        scan.finished_at = datetime.now(timezone.utc)
        db.commit()
    except Exception as exc:
        if "scan" in locals() and scan is not None:
            scan.status = "failed"
            scan.current_phase = "failed"
            scan.error_message = str(exc)
            scan.finished_at = datetime.now(timezone.utc)
            db.commit()
        raise
    finally:
        db.close()


def launch_scan(scan_id: int, inline: bool = False) -> None:
    if inline:
        _run_scan(scan_id)
        return
    process = multiprocessing.Process(target=_run_scan, args=(scan_id,), daemon=True)
    process.start()
