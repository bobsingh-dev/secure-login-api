import time
import json

import jwt
import pytest

from cryptography.hazmat.primitives.asymmetric import rsa
from fastapi.testclient import TestClient

from app.main import app
from app.config import ISSUER, KEYCLOAK_AUDIENCE
from app import security


client = TestClient(app)


@pytest.fixture
def private_key(monkeypatch):

    key = rsa.generate_private_key(
        public_exponent=65537,
        key_size=2048,
    )

    public_jwk = json.loads(
        jwt.algorithms.RSAAlgorithm.to_jwk(key.public_key())
    )

    public_jwk.update({
        "kid": "test-key",
        "alg": "RS256",
        "use": "sig",
    })

    test_jwks = jwt.PyJWKClient(security.JWKS_URI)

    monkeypatch.setattr(
        test_jwks,
        "fetch_data",
        lambda: {"keys": [public_jwk]},
    )

    monkeypatch.setattr(
        security,
        "jwks_client",
        test_jwks,
    )

    return key


def create_token(private_key, **overrides):

    payload = {
        "iss": ISSUER,
        "aud": KEYCLOAK_AUDIENCE,
        "sub": "test-user-123",
        "preferred_username": "bob",
        "typ": "Bearer",
        "exp": int(time.time()) + 300,
    }

    payload.update(overrides)

    return jwt.encode(
        payload,
        private_key,
        algorithm="RS256",
        headers={"kid": "test-key"},
    )


def test_public_endpoint():
    response = client.get("/health")

    assert response.status_code == 200


def test_missing_token():
    response = client.get("/api/me")

    assert response.status_code == 401


def test_invalid_token():
    response = client.get(
        "/api/me",
        headers={"Authorization": "Bearer invalid-token"},
    )

    assert response.status_code == 401


def test_valid_token(private_key):
    token = create_token(private_key)

    response = client.get(
        "/api/me",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 200
    assert response.json()["username"] == "bob"


def test_expired_token(private_key):
    token = create_token(
        private_key,
        exp=int(time.time()) - 60,
    )

    response = client.get(
        "/api/me",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 401


def test_wrong_audience(private_key):
    token = create_token(
        private_key,
        aud="another-api",
    )

    response = client.get(
        "/api/me",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 401


def test_wrong_issuer(private_key):
    token = create_token(
        private_key,
        iss="https://example.com",
    )

    response = client.get(
        "/api/me",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 401
