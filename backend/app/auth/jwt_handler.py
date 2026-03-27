import uuid
import jwt
from datetime import datetime, timezone
from app.core.config import get_settings


settings = get_settings()


def decode_token(token: str) -> dict:
    return jwt.decode(token, settings.secret_key, algorithms=[settings.jwt_algorithm])


def verify_access_token(token: str) -> int:
    payload = decode_token(token)
    if payload.get("type") != "access":
        raise jwt.InvalidTokenError("Invalid token type")

    sub = payload.get("sub")
    if sub is None:
        raise jwt.InvalidTokenError("Missing sub claim")
    return int(sub)


def verify_refresh_token(token: str) -> tuple[int, str]:
    payload = decode_token(token)
    if payload.get("type") != "refresh":
        raise jwt.InvalidTokenError("Invalid token type")

    sub = payload.get("sub")
    jti = payload.get("jti")
    if sub is None or jti is None:
        raise jwt.InvalidTokenError("Missing sub or jti claim")

    return int(sub), jti


def create_token_context() -> tuple[str, datetime, datetime]:
    jti = str(uuid.uuid4())
    now = datetime.now(timezone.utc)
    refresh_exp = now + settings.refresh_token_expire
    return jti, now, refresh_exp


def create_tokens(
    *, user_id: int, jti: str, now: datetime, refresh_exp: datetime
) -> tuple[str, str]:
    sub = str(user_id)

    access_payload = {
        "sub": sub,
        "type": "access",
        "iat": now,
        "exp": now + settings.access_token_expire,
    }
    refresh_payload = {
        "sub": sub,
        "type": "refresh",
        "jti": jti,
        "iat": now,
        "exp": refresh_exp,
    }

    access_token = jwt.encode(
        access_payload, settings.secret_key, algorithm=settings.jwt_algorithm
    )
    refresh_token = jwt.encode(
        refresh_payload, settings.secret_key, algorithm=settings.jwt_algorithm
    )

    return access_token, refresh_token
