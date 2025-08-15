from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app import models, schemas
from app.auth import get_current_user

router = APIRouter(prefix="/shares", tags=["shares"])

@router.post("", status_code=status.HTTP_201_CREATED)
def create_share(
    payload: schemas.ShareCreate,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    post = db.query(models.Post).get(payload.post_id)
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")

    existing = (
        db.query(models.Share)
        .filter_by(user_id=user.id, post_id=payload.post_id)
        .first()
    )
    if existing:
        return {"shared": True, "already": True}

    sh = models.Share(user_id=user.id, post_id=payload.post_id)
    db.add(sh)
    db.commit()
    return {"shared": True}

@router.delete("/{post_id}")
def delete_share(
    post_id: int,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    sh = db.query(models.Share).filter_by(user_id=user.id, post_id=post_id).first()
    if not sh:
        return {"shared": False, "removed": False}
    db.delete(sh)
    db.commit()
    return {"shared": False, "removed": True}

@router.get("", response_model=List[schemas.ShareOut])
def list_my_shares(
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    return (
        db.query(models.Share)
        .filter_by(user_id=user.id)
        .order_by(models.Share.created_at.desc())
        .all()
    )

@router.get("/{post_id}")
def is_shared(
    post_id: int,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    mine = (
        db.query(models.Share)
        .filter_by(user_id=user.id, post_id=post_id)
        .first()
        is not None
    )
    count = db.query(models.Share).filter_by(post_id=post_id).count()
    return {"shared": mine, "shares_count": count}
