import os
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import List, Optional

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from sqlalchemy.orm import Session

from app import models, schemas
from app.auth import get_current_user
from app.database import get_db

MEDIA_DIR = os.getenv("MEDIA_DIR", "media")
Path(MEDIA_DIR).mkdir(parents=True, exist_ok=True)
Path(os.path.join(MEDIA_DIR, "stories")).mkdir(parents=True, exist_ok=True)

router = APIRouter(prefix="/stories", tags=["Stories"])


def _media_url(path: str) -> str:
    return f"/media/{path}"


# Créer une story (image/vidéo) + caption optionnelle + durée
@router.post("", response_model=schemas.StoryOut)
def create_story(
    caption: Optional[str] = Form(None),
    expires_in_hours: int = Form(24),
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    now = datetime.now(tz=timezone.utc)
    ext = Path(file.filename).suffix.lower()
    fname = f"story_{user.id}_{int(now.timestamp())}{ext}"
    rel = f"stories/{fname}"
    full = Path(MEDIA_DIR) / rel
    with open(full, "wb") as f:
        f.write(file.file.read())

    expires_at = now + timedelta(hours=expires_in_hours)
    s = models.Story(
        user_id=user.id,
        media_path=rel,
        caption=caption,
        expires_at=expires_at,
    )
    db.add(s)
    db.commit()
    db.refresh(s)
    return schemas.StoryOut(
        id=s.id,
        user_id=s.user_id,
        media_url=_media_url(s.media_path),
        caption=s.caption,
        created_at=s.created_at,
        expires_at=s.expires_at,
    )


# Lister toutes les stories non expirées (feed)
@router.get("", response_model=List[schemas.StoryOut])
def list_stories(
    db: Session = Depends(get_db), user: models.User = Depends(get_current_user)
):
    now = datetime.now(tz=timezone.utc)
    stories = (
        db.query(models.Story)
        .filter(models.Story.expires_at > now)
        .order_by(models.Story.created_at.desc())
        .all()
    )
    return [
        schemas.StoryOut(
            id=s.id,
            user_id=s.user_id,
            media_url=_media_url(s.media_path),
            caption=s.caption,
            created_at=s.created_at,
            expires_at=s.expires_at,
        )
        for s in stories
    ]


# Mes stories
@router.get("/me", response_model=List[schemas.StoryOut])
def my_stories(
    db: Session = Depends(get_db), user: models.User = Depends(get_current_user)
):
    stories = (
        db.query(models.Story)
        .filter(models.Story.user_id == user.id)
        .order_by(models.Story.created_at.desc())
        .all()
    )
    return [
        schemas.StoryOut(
            id=s.id,
            user_id=s.user_id,
            media_url=_media_url(s.media_path),
            caption=s.caption,
            created_at=s.created_at,
            expires_at=s.expires_at,
        )
        for s in stories
    ]


# Supprimer une de mes stories
@router.delete("/{story_id}")
def delete_story(
    story_id: int,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    s = (
        db.query(models.Story)
        .filter(models.Story.id == story_id, models.Story.user_id == user.id)
        .first()
    )
    if not s:
        raise HTTPException(status_code=404, detail="Story not found")
    # Optionnel: supprimer le fichier média
    try:
        full = Path(MEDIA_DIR) / s.media_path
        if full.exists():
            full.unlink()
    except Exception:
        pass
    db.delete(s)
    db.commit()
    return {"deleted": True}
