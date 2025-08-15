from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app import models, schemas
from app.auth import get_current_user
from app.database import get_db

router = APIRouter(prefix="/profile", tags=["Profile"])


@router.get("/me", response_model=schemas.ProfileOut)
def get_my_profile(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    try:
        prof = (
            db.query(models.Profile)
            .filter(models.Profile.user_id == current_user.id)
            .first()
        )
        if not prof:
            prof = models.Profile(user_id=current_user.id)
            db.add(prof)
            db.commit()
            db.refresh(prof)
        return prof
    except Exception as e:
        print("PROFILE /me ERROR:", repr(e))
        raise HTTPException(status_code=500, detail=f"PROFILE_ERROR: {e}")


@router.put("", response_model=schemas.ProfileOut)
def update_profile(
    payload: schemas.ProfileUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    try:
        prof = (
            db.query(models.Profile)
            .filter(models.Profile.user_id == current_user.id)
            .first()
        )
        if not prof:
            prof = models.Profile(user_id=current_user.id)
            db.add(prof)
            db.commit()
            db.refresh(prof)

        if payload.full_name is not None:
            prof.full_name = payload.full_name
        if payload.bio is not None:
            prof.bio = payload.bio
        if payload.birthdate is not None:
            prof.birthdate = payload.birthdate
        if payload.location is not None:
            prof.location = payload.location

        db.commit()
        db.refresh(prof)
        return prof
    except Exception as e:
        print("PROFILE PUT ERROR:", repr(e))
        raise HTTPException(status_code=500, detail=f"PROFILE_ERROR: {e}")
