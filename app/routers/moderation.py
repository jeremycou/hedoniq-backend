from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app import models, schemas
from app.auth import get_current_user
from app.database import get_db

router = APIRouter(prefix="/reports", tags=["Moderation"])


@router.post(
    "", response_model=schemas.ReportOut, summary="Créer un signalement (post ou user)"
)
def create_report(
    payload: schemas.ReportCreate,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    # Vérifications cibles
    if payload.post_id:
        post = db.query(models.Post).filter(models.Post.id == payload.post_id).first()
        if not post:
            raise HTTPException(status_code=404, detail="Post not found")
    if payload.reported_user_id:
        reported = (
            db.query(models.User)
            .filter(models.User.id == payload.reported_user_id)
            .first()
        )
        if not reported:
            raise HTTPException(status_code=404, detail="User to report not found")

    obj = models.Report(
        reporter_id=user.id,
        post_id=payload.post_id,
        reported_user_id=payload.reported_user_id,
        reason=payload.reason,
        status="open",
    )
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


@router.get("/me", summary="Mes signalements", response_model=list[schemas.ReportOut])
def my_reports(
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    items = (
        db.query(models.Report)
        .filter(models.Report.reporter_id == user.id)
        .order_by(models.Report.id.desc())
        .all()
    )
    return items
