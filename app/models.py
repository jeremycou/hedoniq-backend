from sqlalchemy import (
    Column,
    DateTime,
    ForeignKey,
    Integer,
    String,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import relationship

from app.database import Base


# --- Utilisateur ---
class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


# --- Post (texte, disponibilité, voyage, lieu) ---
class Post(Base):
    __tablename__ = "posts"
    id = Column(Integer, primary_key=True, index=True)
    content = Column(String(2000), nullable=False)
    media_path = Column(String(500), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    # Type de post: "text" | "availability" | "travel" | "venue"
    post_type = Column(String(30), nullable=False, default="text")

    # Disponibilités (availability)
    start_at = Column(DateTime(timezone=True), nullable=True)
    end_at = Column(DateTime(timezone=True), nullable=True)
    location_text = Column(String(255), nullable=True)

    # Voyage (travel)
    destination_text = Column(String(255), nullable=True)

    # Lieu (venue: club/sauna)
    venue_type = Column(String(30), nullable=True)  # "club" ou "sauna"
    venue_name = Column(String(255), nullable=True)
    city = Column(String(120), nullable=True)
    country = Column(String(120), nullable=True)


# --- Like ---
class Like(Base):
    __tablename__ = "likes"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    post_id = Column(Integer, ForeignKey("posts.id"), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    __table_args__ = (UniqueConstraint("user_id", "post_id", name="uq_like_user_post"),)


# --- Commentaire ---
class Comment(Base):
    __tablename__ = "comments"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    post_id = Column(Integer, ForeignKey("posts.id"), nullable=False)
    content = Column(String(1000), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


# --- Enregistrement (Bookmark) ---
class Bookmark(Base):
    __tablename__ = "bookmarks"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    post_id = Column(Integer, ForeignKey("posts.id"), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    __table_args__ = (
        UniqueConstraint("user_id", "post_id", name="uq_bookmark_user_post"),
    )


# --- Partage ---
class Share(Base):
    __tablename__ = "shares"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    post_id = Column(Integer, ForeignKey("posts.id"), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    __table_args__ = (
        UniqueConstraint("user_id", "post_id", name="uq_share_user_post"),
    )


# --- Signalement ---
class Report(Base):
    __tablename__ = "reports"
    id = Column(Integer, primary_key=True, index=True)
    reporter_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    post_id = Column(
        Integer, ForeignKey("posts.id"), nullable=True
    )  # si signalement d’un post
    reported_user_id = Column(
        Integer, ForeignKey("users.id"), nullable=True
    )  # si signalement d’un user
    reason = Column(String(500), nullable=True)
    status = Column(String(50), nullable=False, default="open")  # open|reviewed|closed
    created_at = Column(DateTime(timezone=True), server_default=func.now())


# --- Story 24h (image/vidéo) ---
class Story(Base):
    __tablename__ = "stories"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    media_path = Column(String(500), nullable=False)  # ex: "stories/xxx.jpg" ou ".mp4"
    caption = Column(String(500), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    expires_at = Column(
        DateTime(timezone=True), nullable=False
    )  # ---------- Profile (ultra simple) ----------


from datetime import datetime

from sqlalchemy import Column, Date, DateTime, ForeignKey, Integer, String, Text


class Profile(Base):
    __tablename__ = "profiles"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(
        Integer, ForeignKey("users.id"), unique=True, index=True, nullable=False
    )

    full_name = Column(String(100), nullable=True)
    bio = Column(Text, nullable=True)
    birthdate = Column(Date, nullable=True)
    location = Column(String(100), nullable=True)
    avatar_url = Column(String(255), nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False
    )

    # relation simple pour éviter les soucis de back_populates manquant côté User
    user = relationship("User")
