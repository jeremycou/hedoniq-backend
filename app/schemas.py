from datetime import date, datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, EmailStr


class ProfileUpdate(BaseModel):
    full_name: Optional[str] = None
    bio: Optional[str] = None
    birthdate: Optional[date] = None
    location: Optional[str] = None


class ProfileOut(BaseModel):
    id: int
    user_id: int
    full_name: Optional[str] = None
    bio: Optional[str] = None
    avatar_url: Optional[str] = None
    birthdate: Optional[date] = None
    location: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class UserSignup(BaseModel):
    email: EmailStr
    password: str


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


# ---------- Posts (avec types avancés) ----------
class PostCreate(BaseModel):
    content: str
    media_filename: Optional[str] = None  # nom du fichier uploadé (si présent)

    # type du post
    post_type: Optional[str] = "text"  # "text" | "availability" | "travel" | "venue"

    # availability
    start_at: Optional[datetime] = None
    end_at: Optional[datetime] = None
    location_text: Optional[str] = None

    # travel
    destination_text: Optional[str] = None

    # venue (club/sauna)
    venue_type: Optional[str] = None  # "club" ou "sauna"
    venue_name: Optional[str] = None
    city: Optional[str] = None
    country: Optional[str] = None


class PostOut(BaseModel):
    id: int
    content: str
    created_at: datetime
    user_id: int
    media_url: Optional[str] = None

    # compteurs pratiques (si l'API les renvoie)
    likes_count: Optional[int] = 0
    comments_count: Optional[int] = 0

    model_config = ConfigDict(from_attributes=True)


# ---------- Likes / Bookmarks ----------
class LikeResponse(BaseModel):
    liked: bool
    likes_count: int


class BookmarkResponse(BaseModel):
    bookmarked: bool


# ---------- Comments ----------
class CommentCreate(BaseModel):
    content: str


class CommentOut(BaseModel):
    id: int
    content: str
    created_at: datetime
    user_id: int
    post_id: int

    model_config = ConfigDict(from_attributes=True)


# ---------- Stories ----------
class StoryIn(BaseModel):
    caption: Optional[str] = None
    expires_in_hours: Optional[int] = 24


class StoryOut(BaseModel):
    id: int
    user_id: int
    media_url: str
    caption: Optional[str] = None
    created_at: datetime
    expires_at: datetime

    model_config = ConfigDict(from_attributes=True)


# ---------- (optionnel) Shares ----------
class ShareOut(BaseModel):
    id: int
    post_id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


# ---------- Alias rétro-compat pour auth.py ----------
class UserCreate(UserSignup):
    pass


# ---------- Shares (réponse toggle/partage) ----------


class ShareResponse(BaseModel):
    shared: bool  # True si l'action a abouti à un partage, False si annulation
    shares_count: int  # compteur total de partages pour le post
    share_id: Optional[int] = None  # id du partage créé (si pertinent)


# ---------- Reports (signalements) ----------


class ReportCreate(BaseModel):
    # Un report peut viser un post OU un utilisateur
    reason: Optional[str] = None


class ReportOut(BaseModel):
    id: int
    reporter_id: int
    post_id: Optional[int] = None
    reported_user_id: Optional[int] = None
    reason: Optional[str] = None
    status: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


# ---------- Bookmarks ----------


class BookmarkCreate(BaseModel):
    post_id: int


class BookmarkOut(BaseModel):
    id: int
    user_id: int
    post_id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


# ====== /Users/jeremy/Library/Mobile Documents/com~apple~CloudDocs/hedoniq back/hedoniq-backend/app/schemas.py ======
# ---------- Shares (création/liste) ----------


class ShareCreate(BaseModel):
    post_id: int


class ShareOut(BaseModel):
    id: int
    user_id: int
    post_id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


# ---------- Profile ----------


class ProfileUpdate(BaseModel):
    full_name: Optional[str] = None
    bio: Optional[str] = None
    birthdate: Optional[date] = None
    location: Optional[str] = None


class ProfileOut(BaseModel):
    id: int
    user_id: int
    full_name: Optional[str] = None
    bio: Optional[str] = None
    avatar_url: Optional[str] = None
    birthdate: Optional[date] = None
    location: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ProfileCreate(BaseModel):
    full_name: Optional[str] = None
    bio: Optional[str] = None
    birthdate: Optional[date] = None
    location: Optional[str] = None


# ----------------- Feed schema -----------------
from datetime import datetime
from typing import Optional


class FeedItem(BaseModel):
    id: int
    content: str
    created_at: datetime
    author_id: int
    image_url: Optional[str] = None

    likes_count: int = 0
    bookmarks_count: int = 0
    comments_count: int = 0

    is_liked: bool = False
    is_bookmarked: bool = False

    # pour compat Pydantic v2 (lecture depuis ORM si besoin)
    model_config = ConfigDict(from_attributes=True)
