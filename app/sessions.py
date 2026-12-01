import secrets
import time


sessions: dict[str, dict] = {}


def create_session(user: dict, expires_at: int) -> str:
    session_id = secrets.token_urlsafe(32)

    sessions[session_id] = {
        "user": user,
        "expires_at": min(expires_at, int(time.time()) + 3600),
    }

    return session_id



def get_session(session_id: str) -> dict | None:
    session = sessions.get(session_id)

    if session is None:
        return None

    if time.time() >= session["expires_at"]:
        sessions.pop(session_id, None)
        return None

    return session



def delete_session(session_id: str) -> None:
    sessions.pop(session_id, None)
