from app.routes import router
from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import RedirectResponse

from starlette.middleware.sessions import SessionMiddleware
from starlette.concurrency import run_in_threadpool

from authlib.integrations.base_client import OAuthError

from app.auth import oauth
from app.config import SESSION_SECRET, REDIRECT_URI
from app.security import validate_access_token

from app.sessions import (
    create_session,
    get_session,
    delete_session,
)


app = FastAPI(title="Secure Login API")
app.include_router(router)

app.add_middleware(
    SessionMiddleware,
    secret_key=SESSION_SECRET,
    same_site="lax",
    https_only=False,
    max_age=3600,
)


@app.get("/")
def home():
    return {"message": "Secure Login API"}


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.get("/login")
async def login(request: Request):
    return await oauth.keycloak.authorize_redirect(
        request,
        REDIRECT_URI,
    )


@app.get("/callback")
async def callback(request: Request):
    try:
        token = await oauth.keycloak.authorize_access_token(request)
    except OAuthError:
        raise HTTPException(
            status_code=400,
            detail="Authentication failed",
        )

    user = token.get("userinfo")
    access_token = token.get("access_token")

    if not user or not access_token:
        raise HTTPException(
            status_code=401,
            detail="Invalid authentication response",
        )

    claims = await run_in_threadpool(
        validate_access_token,
        access_token,
    )

    if claims["sub"] != user["sub"]:
        raise HTTPException(
            status_code=401,
            detail="Token subject mismatch",
        )

    old_session_id = request.session.get("session_id")

    if old_session_id:
        delete_session(old_session_id)

    request.session.clear()

    session_id = create_session(
        user={
            "sub": claims["sub"],
            "username": user.get("preferred_username"),
        },
        expires_at=claims["exp"],
    )

    request.session["session_id"] = session_id

    return RedirectResponse(url="/profile")


@app.get("/profile")
def profile(request: Request):
    session_id = request.session.get("session_id")

    if not session_id:
        raise HTTPException(
            status_code=401,
            detail="Not authenticated",
        )

    session = get_session(session_id)

    if session is None:
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired session",
        )

    return session["user"]


@app.post("/logout")
def logout(request: Request):
    if request.headers.get("origin") != "http://localhost:8000":
        raise HTTPException(
            status_code=403,
            detail="Invalid request origin",
        )

    session_id = request.session.get("session_id")

    if session_id:
        delete_session(session_id)

    request.session.clear()

    return {"message": "Logged out successfully"}


