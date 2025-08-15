from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app import models, schemas
from app.auth import get_current_user

router = APIRouter(prefix="/bookmarks", tags=["bookmarks"])

@router.post("", status_code=status.HTTP_201_CREATED)
def add_bookmark(
    payload: schemas.BookmarkCreate,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    post = db.query(models.Post).get(payload.post_id)
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")

    existing = (
        db.query(models.Bookmark)
        .filter_by(user_id=user.id, post_id=payload.post_id)
        .first()
    )
    if existing:
        return {"bookmarked": True, "already": True}

    b = models.Bookmark(user_id=user.id, post_id=payload.post_id)
    db.add(b)
    db.commit()
    return {"bookmarked": True}

@router.delete("/{post_id}")
def remove_bookmark(
    post_id: int,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    bm = db.query(models.Bookmark).filter_by(user_id=user.id, post_id=post_id).first()
    if not bm:
        return {"bookmarked": False, "removed": False}
    db.delete(bm)
    db.commit()
    return {"bookmarked": False, "removed": True}

@router.get("", response_model=List[schemas.BookmarkOut])
def list_bookmarks(
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    return (
        db.query(models.Bookmark)
        .filter_by(user_id=user.id)
        .order_by(models.Bookmark.created_at.desc())
        .all()
    )

@router.get("/{post_id}")
def is_bookmarked(
    post_id: int,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    exists = (
        db.query(models.Bookmark)
        .filter_by(user_id=user.id, post_id=post_id)
        .first()
        is not None
    )
    return {"bookmarked": exists}
