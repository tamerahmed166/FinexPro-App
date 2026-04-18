"""كوكيز رمز التجديد (HttpOnly) — لا تُعرَض في JSON للمتصفح."""

from typing import Optional

from starlette.responses import Response

from core.config import settings


def refresh_cookie_max_age_seconds() -> int:
    return int(settings.REFRESH_TOKEN_EXPIRE_DAYS) * 86400


def _refresh_cookie_secure() -> bool:
    env = (settings.ENVIRONMENT or "").strip().lower()
    return env in {"prod", "production"}


def attach_refresh_cookie(response: Response, token: str) -> None:
    response.set_cookie(
        key=settings.REFRESH_COOKIE_NAME,
        value=token,
        max_age=refresh_cookie_max_age_seconds(),
        httponly=True,
        secure=_refresh_cookie_secure(),
        samesite="lax",
        path="/api/v1",
    )


def clear_refresh_cookie(response: Response) -> None:
    response.delete_cookie(
        settings.REFRESH_COOKIE_NAME,
        path="/api/v1",
    )
