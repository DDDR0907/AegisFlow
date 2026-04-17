from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.models.scan import Scan
from app.services.reporting import render_html_report, render_pdf_report


router = APIRouter(tags=["reports"])


@router.get("/reports/{scan_id}.html")
def get_html_report(scan_id: int, lang: str | None = None, db: Session = Depends(get_db)) -> FileResponse:
    scan = db.query(Scan).filter(Scan.id == scan_id).first()
    if scan is None:
        raise HTTPException(status_code=404, detail="Scan not found")
    path = Path(scan.report_html_path) if scan.report_html_path else render_html_report(db, scan, lang)
    return FileResponse(path, media_type="text/html", filename=path.name)


@router.get("/reports/{scan_id}.pdf")
def get_pdf_report(scan_id: int, lang: str | None = None, db: Session = Depends(get_db)) -> FileResponse:
    scan = db.query(Scan).filter(Scan.id == scan_id).first()
    if scan is None:
        raise HTTPException(status_code=404, detail="Scan not found")
    path = Path(scan.report_pdf_path) if scan.report_pdf_path else render_pdf_report(db, scan, lang)
    return FileResponse(path, media_type="application/pdf", filename=path.name)
