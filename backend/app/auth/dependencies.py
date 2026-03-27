from fastapi import Request, Response, HTTPException
from jwt import ExpiredSignatureError, InvalidTokenError
from app.core.config import get_settings
from app.auth.jwt_handler import verify_access_token


settings = get_settings()


def set_auth_cookies(response: Response, access_token: str, refresh_token: str) -> None:
    cookie_secure = settings.cookie_secure
    cookie_samesite = settings.cookie_samesite
    if cookie_samesite == "none" and not cookie_secure:
        cookie_secure = True

    cookie_kwargs = {
        "httponly": True,
        "secure": cookie_secure,
        "samesite": cookie_samesite,
        "path": "/",
    }
    if settings.cookie_domain:
        cookie_kwargs["domain"] = settings.cookie_domain

    response.set_cookie(
        key="access_token",
        value=access_token,
        max_age=settings.access_token_expire_seconds,
        **cookie_kwargs,
    )
    response.set_cookie(
        key="refresh_token",
        value=refresh_token,
        max_age=settings.refresh_token_expire_seconds,
        **cookie_kwargs,
    )


def get_user_id(request: Request) -> int:
    access_token = request.cookies.get("access_token")
    if not access_token:
        raise HTTPException(detail="Access token missing", status_code=401)
    try:
        return verify_access_token(access_token)
    except ExpiredSignatureError:
        raise HTTPException(detail="Access token expired", status_code=401)
    except InvalidTokenError:
        raise HTTPException(detail="Invalid access token", status_code=401)


def get_user_id_optional(request: Request) -> int | None:
    access_token = request.cookies.get("access_token")
    if not access_token:
        return None

    try:
        return verify_access_token(access_token)
    except (ExpiredSignatureError, InvalidTokenError):
        return None
