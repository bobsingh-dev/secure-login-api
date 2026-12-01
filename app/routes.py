from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

from app.security import validate_access_token

router = APIRouter()

bearer_scheme = HTTPBearer(auto_error=False)


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
) -> dict:

    if credentials is None:
        raise HTTPException(
            status_code=401,
            detail="Missing access token",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return validate_access_token(credentials.credentials)


@router.get("/api/me")
def get_me(user: dict = Depends(get_current_user)):
    return {
        "sub": user["sub"],
        "username": user.get("preferred_username"),
    }
