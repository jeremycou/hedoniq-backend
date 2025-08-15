from datetime import date, datetime
from typing import Optional

from pydantic import BaseModel, Field

try:
    from pydantic import ConfigDict  # pydantic v2
except Exception:
    ConfigDict = None


class ProfileUpdate(BaseModel):
    # autorise l'alias "city" et ignore les champs inconnus
    if ConfigDict is not None:
        model_config = ConfigDict(populate_by_name=True, extra="ignore")  # v2
    display_name: Optional[str] = None
    bio: Optional[str] = None
    birthdate: Optional[date] = None
    location: Optional[str] = Field(default=None, alias="city")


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

    class Config:  # pydantic v1 compat
        from_attributes = True
