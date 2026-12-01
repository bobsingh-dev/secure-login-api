import jwt
from jwt import PyJWKClient
from jwt.exceptions import PyJWTError

from fastapi import HTTPException
from app.config import ISSUER, KEYCLOAK_AUDIENCE


JWKS_URI = f"{ISSUER}/protocol/openid-connect/certs"

jwks_client = PyJWKClient(JWKS_URI, timeout=5)



def validate_access_token(token: str) -> dict:
    try:
        signing_key = jwks_client.get_signing_key_from_jwt(token)

        payload = jwt.decode(
            token,
            signing_key.key,
            algorithms=["RS256"],
            issuer=ISSUER,
            audience=KEYCLOAK_AUDIENCE,
            options={
                "require": ["exp", "iss", "aud", "sub"]
            },
        )

        if payload.get("typ") != "Bearer":
            raise HTTPException(
                status_code=401,
                detail="Invalid token type",
            )

        return payload

    except PyJWTError:
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired access token",
            headers={"WWW-Authenticate": "Bearer"},
        )


