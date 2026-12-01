import os

from dotenv import load_dotenv

load_dotenv()

KEYCLOAK_URL = os.environ["KEYCLOAK_URL"]
KEYCLOAK_REALM = os.environ["KEYCLOAK_REALM"]
KEYCLOAK_CLIENT_ID = os.environ["KEYCLOAK_CLIENT_ID"]
KEYCLOAK_CLIENT_SECRET = os.environ["KEYCLOAK_CLIENT_SECRET"]
KEYCLOAK_AUDIENCE = os.environ["KEYCLOAK_AUDIENCE"]

SESSION_SECRET = os.environ["SESSION_SECRET"]

ISSUER = f"{KEYCLOAK_URL}/realms/{KEYCLOAK_REALM}"

DISCOVERY_URL = f"{ISSUER}/.well-known/openid-configuration"

REDIRECT_URI = "http://localhost:8000/callback"
