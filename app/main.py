from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware

from app.auth import router as auth_router
from app.routers.health import router as health_router
from app.routers.posts import router as posts_router
from app.routers.profile import router as profile_router

app = FastAPI(title="Hedoniq API")


app.include_router(health_router)

# CORS large en local (utile pour ton testeur HTML)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# --- Middleware : propage le cookie "Authorization" vers l'en-tête ---
@app.middleware("http")
async def auth_cookie_to_header_for_swagger(request: Request, call_next):
    headers = list(request.scope.get("headers", []))
    if not any(k == b"authorization" for k, _ in headers):
        cookie_val = request.cookies.get("Authorization")
        if cookie_val:
            headers.append((b"authorization", cookie_val.encode()))
            request.scope["headers"] = headers
    return await call_next(request)


# --- IMPORTS DIRECTS, SANS TRY/EXCEPT : plus robuste et visible dans /docs ---

# ajoute-les autres si besoin :
# from app.routers.stories import router as stories_router
# from app.routers.bookmarks import router as bookmarks_router
# from app.routers.reports import router as reports_router
# from app.routers.likes import router as likes_router

# --- Inclusion des routeurs (pas de prefix supplémentaire) ---
app.include_router(auth_router)
app.include_router(profile_router)
app.include_router(posts_router)
# app.include_router(stories_router)
# app.include_router(bookmarks_router)
# app.include_router(reports_router)
# app.include_router(likes_router)


@app.get("/_debug/routes")
def routes():
    return [
        {"path": r.path, "name": r.name, "methods": list(r.methods or [])}
        for r in app.router.routes
    ]


@app.get("/healthz")
def healthz():
    return {"ok": True}


@app.get("/version", tags=["Meta"])
def version():
    """
    Simple endpoint de meta: retourne la version backend.
    """
    return {"version": "0.1.0"}
