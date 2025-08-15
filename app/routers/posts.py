import os
import uuid
from datetime import datetime
from typing import (
    List,  # OK même si pas en haut du fichier
    Optional,
)

import aiofiles
from fastapi import APIRouter, Depends, File, Form, HTTPException, Response, UploadFile
from sqlalchemy.orm import Session

from app import models, schemas
from app.auth import get_current_user
from app.database import get_db

router = APIRouter(prefix="/posts", tags=["Posts"])

MEDIA_ROOT = os.path.join(os.getcwd(), "media", "posts")
MEDIA_URL_PREFIX = "/media/posts"


# ---------- Helpers ----------


def _media_url_from_path(path: Optional[str]) -> Optional[str]:
    if not path:
        return None
    name = path.split("/")[-1] if "/" in path else path
    return f"{MEDIA_URL_PREFIX}/{name}"


async def _save_upload(file: UploadFile) -> str:
    os.makedirs(MEDIA_ROOT, exist_ok=True)
    ext = ""
    if file.filename and "." in file.filename:
        ext = "." + file.filename.rsplit(".", 1)[1].lower()
    name = f"{uuid.uuid4().hex}{ext}"
    dest_path = os.path.join(MEDIA_ROOT, name)
    async with aiofiles.open(dest_path, "wb") as out:
        while True:
            chunk = await file.read(1024 * 1024)
            if not chunk:
                break
            await out.write(chunk)
    return f"posts/{name}"


def _parse_dt(s: Optional[str]) -> Optional[datetime]:
    if not s:
        return None
    try:
        return datetime.fromisoformat(s)
    except Exception:
        raise HTTPException(
            status_code=422,
            detail=f"Bad datetime format: '{s}'. Use ISO 8601 (ex: 2025-08-14T10:00:00)",
        )


def _post_to_out(p: models.Post) -> dict:
    return {
        "id": p.id,
        "content": p.content,
        "created_at": p.created_at,
        "user_id": p.user_id,
        "media_url": _media_url_from_path(p.media_path),
        "post_type": p.post_type,
        "start_at": p.start_at,
        "end_at": p.end_at,
        "location_text": p.location_text,
        "destination_text": p.destination_text,
        "venue_type": p.venue_type,
        "venue_name": p.venue_name,
        "city": p.city,
        "country": p.country,
        "likes_count": getattr(p, "_likes_count", 0),
        "comments_count": getattr(p, "_comments_count", 0),
    }


# ---------- Endpoints ----------


@router.post("", response_model=schemas.PostOut)
async def create_post(
    content: str = Form(...),
    file: Optional[UploadFile] = File(None),
    # champs optionnels pour types avancés
    post_type: str = Form("text"),
    start_at: Optional[str] = Form(None),
    end_at: Optional[str] = Form(None),
    location_text: Optional[str] = Form(None),
    destination_text: Optional[str] = Form(None),
    venue_type: Optional[str] = Form(None),  # "club" | "sauna"
    venue_name: Optional[str] = Form(None),
    city: Optional[str] = Form(None),
    country: Optional[str] = Form(None),
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    media_path = None
    if file is not None:
        if not isinstance(file, UploadFile):
            pass  # vérif content-type désactivée
        media_path = await _save_upload(file)

    obj = models.Post(
        content=content,
        media_path=media_path,
        user_id=current_user.id,
        post_type=post_type or "text",
        start_at=_parse_dt(start_at),
        end_at=_parse_dt(end_at),
        location_text=location_text,
        destination_text=destination_text,
        venue_type=venue_type,
        venue_name=venue_name,
        city=city,
        country=country,
    )
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return _post_to_out(obj)


@router.get("", response_model=List[schemas.PostOut])
def list_posts(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    posts = db.query(models.Post).order_by(models.Post.created_at.desc()).all()
    for p in posts:
        p._likes_count = (
            db.query(models.Like).filter(models.Like.post_id == p.id).count()
        )
        p._comments_count = (
            db.query(models.Comment).filter(models.Comment.post_id == p.id).count()
        )
    return [_post_to_out(p) for p in posts]


@router.post("/{post_id}/like", response_model=schemas.LikeResponse)
def toggle_like(
    post_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    post = db.get(models.Post, post_id)
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")

    like = (
        db.query(models.Like)
        .filter(models.Like.post_id == post_id, models.Like.user_id == current_user.id)
        .first()
    )

    if like:
        db.delete(like)
        db.commit()
        liked = False
    else:
        like = models.Like(post_id=post_id, user_id=current_user.id)
        db.add(like)
        db.commit()
        liked = True

    count = db.query(models.Like).filter(models.Like.post_id == post_id).count()
    return {"liked": liked, "likes_count": count}


@router.post("/{post_id}/comments", response_model=schemas.CommentOut)
def add_comment(
    post_id: int,
    payload: schemas.CommentCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    post = db.get(models.Post, post_id)
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")

    c = models.Comment(
        post_id=post_id, user_id=current_user.id, content=payload.content
    )
    db.add(c)
    db.commit()
    db.refresh(c)

    return {
        "id": c.id,
        "content": c.content,
        "created_at": c.created_at,
        "user_id": c.user_id,
        "post_id": c.post_id,
    }


@router.get("/{post_id}/comments", response_model=List[schemas.CommentOut])
def list_comments(
    post_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    post = db.get(models.Post, post_id)
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")

    items = (
        db.query(models.Comment)
        .filter(models.Comment.post_id == post_id)
        .order_by(models.Comment.created_at.asc())
        .all()
    )
    return [
        {
            "id": c.id,
            "content": c.content,
            "created_at": c.created_at,
            "user_id": c.user_id,
            "post_id": c.post_id,
        }
        for c in items
    ]


@router.post("/{post_id}/bookmark", response_model=schemas.BookmarkResponse)
def toggle_bookmark(
    post_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    post = db.get(models.Post, post_id)
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")

    bm = (
        db.query(models.Bookmark)
        .filter(
            models.Bookmark.post_id == post_id,
            models.Bookmark.user_id == current_user.id,
        )
        .first()
    )

    if bm:
        db.delete(bm)
        db.commit()
        bookmarked = False
    else:
        bm = models.Bookmark(post_id=post_id, user_id=current_user.id)
        db.add(bm)
        db.commit()
        bookmarked = True

    count = db.query(models.Bookmark).filter(models.Bookmark.post_id == post_id).count()
    return {"bookmarked": bookmarked, "bookmarks_count": count}


@router.post("/{post_id}/share", response_model=schemas.ShareResponse)
def toggle_share(
    post_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    post = db.get(models.Post, post_id)
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")

    existing = (
        db.query(models.Share)
        .filter(
            models.Share.post_id == post_id, models.Share.user_id == current_user.id
        )
        .first()
    )

    share_id = None
    if existing:
        db.delete(existing)
        db.commit()
        shared = False
    else:
        new_share = models.Share(post_id=post_id, user_id=current_user.id)
        db.add(new_share)
        db.commit()
        db.refresh(new_share)
        shared = True
        share_id = new_share.id

    count = db.query(models.Share).filter(models.Share.post_id == post_id).count()
    return {"shared": shared, "shares_count": count, "share_id": share_id}


@router.post("/{post_id}/report", response_model=schemas.ReportOut)
def report_post(
    post_id: int,
    payload: schemas.ReportCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    post = db.get(models.Post, post_id)
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")

    obj = models.Report(
        reporter_id=current_user.id,
        post_id=post_id,
        reason=payload.reason,
        status="open",
    )
    db.add(obj)
    db.commit()
    db.refresh(obj)

    return {
        "id": obj.id,
        "reporter_id": obj.reporter_id,
        "post_id": obj.post_id,
        "reported_user_id": obj.reported_user_id,
        "reason": obj.reason,
        "status": obj.status,
        "created_at": obj.created_at,
    }


# --- Shares: listing + "is_shared" ---


@router.get("/{post_id}/shares", response_model=List[schemas.ShareOut], tags=["Posts"])
def list_post_shares(
    post_id: int,
    offset: int = 0,
    limit: int = 20,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    # Vérifier que le post existe
    post = db.query(models.Post).filter(models.Post.id == post_id).first()
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")

    shares = (
        db.query(models.Share)
        .filter(models.Share.post_id == post_id)
        .order_by(models.Share.created_at.desc())
        .offset(offset)
        .limit(min(limit, 100))
        .all()
    )
    return shares


@router.get(
    "/{post_id}/is_shared", response_model=schemas.ShareResponse, tags=["Posts"]
)
def is_post_shared_by_me(
    post_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    # Vérifier que le post existe
    post = db.query(models.Post).filter(models.Post.id == post_id).first()
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")

    # Est-ce que l'utilisateur courant a déjà partagé ?
    my_share = (
        db.query(models.Share)
        .filter(
            models.Share.post_id == post_id,
            models.Share.user_id == current_user.id,
        )
        .first()
    )

    # Compteur global
    total = db.query(models.Share).filter(models.Share.post_id == post_id).count()

    return schemas.ShareResponse(
        shared=bool(my_share),
        shares_count=total,
        share_id=my_share.id if my_share else None,
    )


# ----- Shares count endpoint -----
@router.get("/{post_id}/shares/count", tags=["Posts"])
def count_shares(
    post_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    total = db.query(models.Share).filter(models.Share.post_id == post_id).count()
    return {"post_id": post_id, "shares_count": total}


@router.get(
    "/{post_id}/likes/count", tags=["Posts"], operation_id="posts_count_likes_v1"
)
def count_likes(post_id: int, db: Session = Depends(get_db)):
    # Vérifier que le post existe
    post = db.get(models.Post, post_id)
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")

    total = db.query(models.Like).filter(models.Like.post_id == post_id).count()
    return {"post_id": post_id, "likes_count": total}


@router.get(
    "/{post_id}/bookmarks/count",
    tags=["Posts"],
    operation_id="posts_count_bookmarks_v1",
)
def count_bookmarks(post_id: int, db: Session = Depends(get_db)):
    post = db.get(models.Post, post_id)
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    total = db.query(models.Bookmark).filter(models.Bookmark.post_id == post_id).count()
    return {"post_id": post_id, "bookmarks_count": total}


@router.get(
    "/{post_id}/is_bookmarked", response_model=schemas.BookmarkResponse, tags=["Posts"]
)
def is_post_bookmarked_by_me(
    post_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    # Vérifier que le post existe
    post = db.query(models.Post).filter(models.Post.id == post_id).first()
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")

    # Est-ce que l'utilisateur courant a déjà bookmarké ?
    my_bm = (
        db.query(models.Bookmark)
        .filter(
            models.Bookmark.post_id == post_id,
            models.Bookmark.user_id == current_user.id,
        )
        .first()
    )
    # Compteur global
    total = db.query(models.Bookmark).filter(models.Bookmark.post_id == post_id).count()

    return schemas.BookmarkResponse(
        bookmarked=bool(my_bm),
        bookmarks_count=total,
    )


@router.get(
    "/{post_id}/is_liked",
    response_model=schemas.LikeResponse,
    tags=["Posts"],
    operation_id="posts_is_liked_v1",
)
def is_post_liked_by_me(
    post_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    post = db.query(models.Post).filter(models.Post.id == post_id).first()
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")

    my_like = (
        db.query(models.Like)
        .filter(models.Like.post_id == post_id, models.Like.user_id == current_user.id)
        .first()
    )
    total = db.query(models.Like).filter(models.Like.post_id == post_id).count()
    return schemas.LikeResponse(liked=bool(my_like), likes_count=total)


@router.get(
    "/{post_id}/likes/count", tags=["Posts"], operation_id="posts_count_likes_v1__dup2"
)
def count_likes(post_id: int, db: Session = Depends(get_db)):
    total = db.query(models.Like).filter(models.Like.post_id == post_id).count()
    return {"post_id": post_id, "likes_count": total}


@router.get(
    "/{post_id}/bookmarks/count",
    tags=["Posts"],
    operation_id="posts_count_bookmarks_v1__dup2",
)
def count_bookmarks(post_id: int, db: Session = Depends(get_db)):
    total = db.query(models.Bookmark).filter(models.Bookmark.post_id == post_id).count()
    return {"post_id": post_id, "bookmarks_count": total}


@router.get("/feed", tags=["Posts"], operation_id="posts_feed_v1")
def get_feed(
    offset: int = 0,
    limit: int = 20,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    """Feed minimal: derniers posts + compteurs + statut like pour l'utilisateur courant."""
    limit = max(1, min(100, limit))
    posts = (
        db.query(models.Post)
        .order_by(models.Post.created_at.desc())
        .offset(offset)
        .limit(limit)
        .all()
    )

    items = []
    for p in posts:
        likes_count = db.query(models.Like).filter(models.Like.post_id == p.id).count()
        bookmarks_count = (
            db.query(models.Bookmark).filter(models.Bookmark.post_id == p.id).count()
        )
        is_liked = (
            db.query(models.Like)
            .filter(models.Like.post_id == p.id, models.Like.user_id == current_user.id)
            .first()
            is not None
        )
        items.append(
            {
                "id": p.id,
                "content": getattr(p, "content", None),
                "image_url": getattr(p, "image_url", None),
                "created_at": p.created_at,
                "author_id": getattr(p, "user_id", None),
                "likes_count": likes_count,
                "bookmarks_count": bookmarks_count,
                "is_liked": is_liked,
            }
        )
    return items


@router.get(
    "/posts/feed",
    tags=["Posts"],
    summary="Get feed",
    description="Latest posts with counters and my like/bookmark flags.",
    operation_id="posts_feed_v2",
    response_model=List[schemas.FeedItem],
)
def list_feed(
    offset: int = 0,
    limit: int = 20,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    posts = (
        db.query(models.Post)
        .order_by(models.Post.created_at.desc())
        .offset(offset)
        .limit(min(limit, 100))
        .all()
    )

    items = []
    for post in posts:
        likes_count = (
            db.query(models.Like).filter(models.Like.post_id == post.id).count()
        )
        bookmarks_count = (
            db.query(models.Bookmark).filter(models.Bookmark.post_id == post.id).count()
        )
        comments_count = (
            db.query(models.Comment).filter(models.Comment.post_id == post.id).count()
        )

        is_liked = (
            db.query(models.Like)
            .filter(
                models.Like.post_id == post.id, models.Like.user_id == current_user.id
            )
            .first()
            is not None
        )

        is_bookmarked = (
            db.query(models.Bookmark)
            .filter(
                models.Bookmark.post_id == post.id,
                models.Bookmark.user_id == current_user.id,
            )
            .first()
            is not None
        )

        items.append(
            dict(
                id=post.id,
                content=post.content,
                created_at=post.created_at,
                author_id=getattr(post, "author_id", None)
                or getattr(post, "user_id", None)
                or post.user_id,
                image_url=getattr(post, "image_url", None)
                or getattr(post, "media_url", None),
                likes_count=likes_count,
                bookmarks_count=bookmarks_count,
                comments_count=comments_count,
                is_liked=is_liked,
                is_bookmarked=is_bookmarked,
            )
        )

    return items


# --- Delete a comment (author or moderator/admin) ---
@router.delete(
    "/comments/{comment_id}",
    tags=["Comments"],
    operation_id="comments_delete_by_id",
    response_model=dict,
)
def delete_comment(
    comment_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    c = db.get(models.Comment, comment_id)
    if not c:
        raise HTTPException(status_code=404, detail="Comment not found")

    is_owner = c.user_id == current_user.id
    is_mod = bool(getattr(current_user, "is_moderator", False)) or (
        getattr(current_user, "role", "").lower() in {"moderator", "admin"}
    )
    is_admin = bool(getattr(current_user, "is_admin", False))

    if not (is_owner or is_mod or is_admin):
        raise HTTPException(status_code=403, detail="Not allowed")

    db.delete(c)
    db.commit()
    return {"deleted": True, "id": comment_id}


# --- end delete ---


@router.delete(
    "/posts/comments/{comment_id}",
    status_code=204,
    tags=["Posts"],
    operation_id="delete_comment",
)
def delete_comment(
    comment_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    c = db.get(models.Comment, comment_id)
    if not c:
        raise HTTPException(status_code=404, detail="Comment not found")
    # Seul l'auteur du commentaire peut le supprimer (ajuste si besoin: auteur du post, admin, etc.)
    if c.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not allowed")
    db.delete(c)
    db.commit()
    return Response(status_code=204)
