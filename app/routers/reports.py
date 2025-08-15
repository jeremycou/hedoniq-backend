from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app import models, schemas
from app.auth import get_current_user
from app.database import get_db

router = APIRouter(prefix="/reports", tags=["reports"])


@router.post("", response_model=schemas.ReportOut, status_code=status.HTTP_201_CREATED)
def create_report(
    payload: schemas.ReportCreate,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    if not payload.post_id and not payload.reported_user_id:
        raise HTTPException(
            status_code=422, detail="Provide post_id or reported_user_id"
        )

    if payload.post_id:
        post = db.query(models.Post).get(payload.post_id)
        if not post:
            raise HTTPException(status_code=404, detail="Post not found")

    if payload.reported_user_id:
        ru = db.query(models.User).get(payload.reported_user_id)
        if not ru:
            raise HTTPException(status_code=404, detail="User to report not found")

    rep = models.Report(
        reporter_id=user.id,
        post_id=payload.post_id,
        reported_user_id=payload.reported_user_id,
        reason=payload.reason or None,
        status="open",
    )
    db.add(rep)
    db.commit()
    db.refresh(rep)
    return rep


@router.get("", response_model=List[schemas.ReportOut])
def list_my_reports(
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    return (
        db.query(models.Report)
        .filter_by(reporter_id=user.id)
        .order_by(models.Report.created_at.desc())
        .all()
    )


@router.get("/{report_id}", response_model=schemas.ReportOut)
def get_report(
    report_id: int,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    rep = db.query(models.Report).get(report_id)
    if not rep or rep.reporter_id != user.id:
        raise HTTPException(status_code=404, detail="Report not found")
    return rep
