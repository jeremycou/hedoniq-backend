from datetime import date, datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict


class ProfileUpdate(BaseModel):
    display_name: Optional[str] = None
    bio: Optional[str] = None
    birthdate: Optional[date] = None
    location: Optional[str] = None


class ProfileOut(BaseModel):
    id: int
    user_id: int
    display_name: Optional[str] = None
    bio: Optional[str] = None
    avatar_url: Optional[str] = None
    birthdate: Optional[date] = None
    location: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    # Pydantic v2 : nécessaire pour retourner un objet SQLAlchemy
    model_config = ConfigDict(from_attributes=True)
