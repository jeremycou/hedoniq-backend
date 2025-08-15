import json
import os
import time
import uuid
from pathlib import Path

import requests

BASE_URL = os.getenv("HEDONIQ_BASE_URL", "http://127.0.0.1:8000")
EMAIL = os.getenv("HEDONIQ_EMAIL") or f"jeremy+{int(time.time())}@test.com"
PASSWORD = os.getenv("HEDONIQ_PASSWORD", "secret123")

POST_MEDIA = os.getenv(
    "HEDONIQ_POST_MEDIA"
)  # chemin optionnel vers image/vidéo pour un post
STORY_MEDIA = os.getenv(
    "HEDONIQ_STORY_MEDIA"
)  # chemin optionnel vers image/vidéo pour une story

s = requests.Session()
token = None


def show(title, data, status=None):
    print("\n" + "=" * 80)
    print(f"{title}")
    if status is not None:
        print(f"HTTP {status}")
    print("-" * 80)
    try:
        print(json.dumps(data, indent=2, ensure_ascii=False))
    except Exception:
        print(str(data))
    print("=" * 80 + "\n")


def call(method, path, **kwargs):
    url = f"{BASE_URL}{path}"
    resp = s.request(method, url, timeout=60, **kwargs)
    try:
        payload = resp.json()
    except Exception:
        payload = resp.text
    return resp.status_code, payload


def auth_headers():
    return {"Authorization": f"Bearer {token}"} if token else {}


def maybe_files(path):
    if not path:
        return None
    p = Path(path).expanduser()
    if p.exists() and p.is_file():
        return {"file": (p.name, p.open("rb"))}
    return None


def main():
    global token

    print(f"➡️  Base URL: {BASE_URL}")
    print(f"➡️  Email utilisé: {EMAIL}")
    print("➡️  Démarrage des tests...\n")

    # 1) SIGNUP (ou LOGIN si existe déjà)
    status, data = call(
        "POST", "/auth/signup", json={"email": EMAIL, "password": PASSWORD}
    )
    if status == 200:
        token = data.get("access_token")
        show("✅ Signup OK", data, status)
    else:
        show("ℹ️ Signup non OK (peut-être déjà créé) → on tente login", data, status)
        status, data = call(
            "POST", "/auth/login", json={"email": EMAIL, "password": PASSWORD}
        )
        if status == 200:
            token = data.get("access_token")
            show("✅ Login OK", data, status)
        else:
            show("❌ Login KO", data, status)
            return

    if not token:
        print("❌ Pas de token JWT, arrêt.")
        return

    # 2) /me
    status, data = call("GET", "/me", headers=auth_headers())
    show("👤 /me", data, status)

    # 3) Créer un post (contenu + média optionnel)
    content = f"Post de test {uuid.uuid4().hex[:8]}"
    files = maybe_files(POST_MEDIA)
    if files:
        # multipart
        status, data = call(
            "POST",
            "/posts",
            headers=auth_headers(),
            files=files,
            data={"content": content},
        )
        show("📝 Création post (multipart)", data, status)
    else:
        # JSON fallback (au cas où l'endpoint l'accepte)
        status, data = call(
            "POST", "/posts", headers=auth_headers(), data={"content": content}
        )
        if status not in (200, 201):
            status, data = call(
                "POST", "/posts", headers=auth_headers(), json={"content": content}
            )
        show("📝 Création post", data, status)

    # 4) Liste des posts
    status, posts = call("GET", "/posts", headers=auth_headers())
    show("🗂️  Liste des posts", posts, status)

    if isinstance(posts, list) and posts:
        post_id = posts[0].get("id") or posts[-1].get("id")
    else:
        print("⚠️  Pas de post trouvé, on ne peut pas liker/commenter/bookmarker.")
        post_id = None

    if post_id:
        # 5) Like
        status, data = call("POST", f"/posts/{post_id}/like", headers=auth_headers())
        show(f"👍 Like post_id={post_id}", data, status)

        # 6) Comment
        status, data = call(
            "POST",
            f"/posts/{post_id}/comments",
            headers=auth_headers(),
            json={"content": "Super post !"},
        )
        show(f"💬 Commenter post_id={post_id}", data, status)

        # 7) Bookmark
        status, data = call(
            "POST", f"/posts/{post_id}/bookmark", headers=auth_headers()
        )
        show(f"🔖 Bookmark post_id={post_id}", data, status)

        # 8) Liste des bookmarks
        status, data = call("GET", "/bookmarks", headers=auth_headers())
        show("🔖 Liste des bookmarks", data, status)

    # 9) Story (media optionnel)
    st_files = maybe_files(STORY_MEDIA)
    if st_files:
        status, data = call(
            "POST",
            "/stories",
            headers=auth_headers(),
            files=st_files,
            data={"caption": "Story de test"},
        )
        show("📺 Création story", data, status)

    # 10) Liste stories
    status, data = call("GET", "/stories", headers=auth_headers())
    show("📚 Stories (toutes)", data, status)

    status, data = call("GET", "/stories/me", headers=auth_headers())
    show("🙋 Stories (moi)", data, status)

    print("\n✅ Tests terminés.")


if __name__ == "__main__":
    main()
