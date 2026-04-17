from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.models.target import Target
from app.schemas.target import TargetCreate, TargetRead
from app.services.normalize import normalize_url


router = APIRouter(tags=["targets"])


@router.post("/targets", response_model=TargetRead)
def create_target(payload: TargetCreate, db: Session = Depends(get_db)) -> Target:
    target = Target(
        name=payload.name,
        base_url=normalize_url(str(payload.base_url)),
        scope_rules=payload.scope_rules or ["/"],
        rate_limit=payload.rate_limit,
        auth_mode=payload.auth_mode,
        allowed_write_paths=payload.allowed_write_paths,
    )
    db.add(target)
    db.commit()
    db.refresh(target)
    return target


@router.get("/targets", response_model=list[TargetRead])
def list_targets(db: Session = Depends(get_db)) -> list[Target]:
    return db.query(Target).order_by(Target.id.desc()).all()
