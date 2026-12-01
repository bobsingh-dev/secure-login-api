# Secure Login API

An authentication API built with Python, FastAPI, and
Keycloak, demonstrating modern identity and API security
practices using OAuth 2.0 and OpenID Connect.

## Features

- OpenID Connect authentication
- Authorization Code flow with PKCE
- JWT validation using JWKS
- Signature, issuer, audience, and expiration verification
- Server-side session management
- Protected REST API endpoints
- Automated security testing with pytest

## Technology Stack

- Python
- FastAPI
- Keycloak
- Authlib
- PyJWT
- Docker Compose
- Pytest

## Architecture

```mermaid
flowchart LR
    U[User] --> F[FastAPI]
    F <-->|OIDC| K[Keycloak]
    F --> J[JWKS Validation]
    J --> R[Protected API]
    F --> S[Session Store]
```

## Getting Started

```bash
git clone https://github.com/bobsingh-dev/secure-login-api.git
cd secure-login-api

python3 -m venv .venv
source .venv/bin/activate

pip install -r requirements.txt

cp .env.example .env
```

Configure the environment variables with your own secrets.

Start Keycloak:

```bash
docker compose up -d
```

Configure Keycloak:

- Realm: `secure-login`
- Client ID: `fastapi-client`
- Client authentication: enabled
- Standard flow: enabled
- PKCE method: S256
- Redirect URI: `http://localhost:8000/callback`
- Custom access-token audience: `secure-login-api`
- Create a test user and copy the client secret into `.env`

Start FastAPI:

```bash
uvicorn app.main:app --reload
```

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | / | Homepage |
| GET | /health | Health check |
| GET | /login | Initiate OIDC login |
| GET | /callback | Authentication callback |
| GET | /profile | Session-protected profile |
| GET | /api/me | JWT-protected endpoint |
| POST | /logout | Invalidate application session |

## Testing

```bash
python -m pytest -v
```

Security tests cover valid credentials, missing credentials,
invalid tokens, expired tokens, incorrect audiences,
and incorrect issuers.

## Security Considerations

- Credentials are excluded from version control.
- JWT signing algorithms are explicitly restricted.
- Access tokens are validated against trusted public keys.
- Sessions expire and can be invalidated.
- This project uses local HTTP and an in-memory session store.
- Production deployments require HTTPS, secure cookies,
  and a persistent session store.

## Author

Robert Singh

GitHub: https://github.com/bobsingh-dev
