from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.models.finding import Finding
from app.schemas.finding import FalsePositiveUpdate, FindingRead


router = APIRouter(tags=["findings"])


@router.get("/scans/{scan_id}/findings", response_model=list[FindingRead])
def list_findings(scan_id: int, db: Session = Depends(get_db)) -> list[Finding]:
    return db.query(Finding).filter(Finding.scan_id == scan_id).order_by(Finding.id.desc()).all()


@router.get("/findings/{finding_id}", response_model=FindingRead)
def get_finding(finding_id: int, db: Session = Depends(get_db)) -> Finding:
    finding = db.query(Finding).filter(Finding.id == finding_id).first()
    if finding is None:
        raise HTTPException(status_code=404, detail="Finding not found")
    return finding


@router.post("/findings/{finding_id}/false-positive", response_model=FindingRead)
def update_false_positive(
    finding_id: int, payload: FalsePositiveUpdate, db: Session = Depends(get_db)
) -> Finding:
    finding = db.query(Finding).filter(Finding.id == finding_id).first()
    if finding is None:
        raise HTTPException(status_code=404, detail="Finding not found")
    finding.false_positive = payload.false_positive
    db.commit()
    db.refresh(finding)
    return finding
