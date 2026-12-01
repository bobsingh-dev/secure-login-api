from authlib.integrations.starlette_client import OAuth

from app.config import (
    KEYCLOAK_CLIENT_ID,
    KEYCLOAK_CLIENT_SECRET,
    DISCOVERY_URL,
)

oauth = OAuth()

oauth.register(
    name="keycloak",
    client_id=KEYCLOAK_CLIENT_ID,
    client_secret=KEYCLOAK_CLIENT_SECRET,
    server_metadata_url=DISCOVERY_URL,
    client_kwargs={
        "scope": "openid profile email",
        "code_challenge_method": "S256",
    },
)
