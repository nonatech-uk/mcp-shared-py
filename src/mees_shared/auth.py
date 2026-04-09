"""Authelia-based authentication for mees.st apps."""

from dataclasses import dataclass

from fastapi import Depends, HTTPException, Request

from mees_shared.db import get_conn


@dataclass
class CurrentUser:
    email: str
    display_name: str
    role: str  # 'admin' | 'readonly'
    allowed_scopes: list[str] | None = None


def get_current_user(
    auth_enabled: bool,
    dev_user_email: str = "stu@mees.st",
    has_scopes: bool = False,
):
    """Factory that returns a FastAPI dependency for the current user.

    Usage in each app::

        from mees_shared.auth import get_current_user
        _get_user = get_current_user(settings.auth_enabled, settings.dev_user_email)

        @router.get("/things")
        def list_things(user: CurrentUser = Depends(_get_user)):
            ...

    For apps with per-user scope filtering (e.g. Finance)::

        _get_user = get_current_user(settings.auth_enabled, has_scopes=True)
    """

    if has_scopes:
        _sql = "SELECT email, display_name, role, allowed_scopes FROM app_user WHERE email = %s"
    else:
        _sql = "SELECT email, display_name, role FROM app_user WHERE email = %s"

    def _resolve(request: Request, conn=Depends(get_conn)) -> CurrentUser:
        if not auth_enabled:
            email = dev_user_email
        else:
            email = request.headers.get("Remote-Email")
            if not email:
                raise HTTPException(401, "Not authenticated")

        cur = conn.cursor()
        cur.execute(_sql, (email,))
        row = cur.fetchone()
        if not row:
            raise HTTPException(403, f"User {email} is not authorised")

        display_name_header = request.headers.get("Remote-Name")
        return CurrentUser(
            email=row[0],
            display_name=display_name_header or row[1],
            role=row[2],
            allowed_scopes=row[3] if has_scopes else None,
        )

    return _resolve


def require_admin(user: CurrentUser) -> CurrentUser:
    """Check that *user* has admin role.  Raise 403 otherwise."""
    if user.role != "admin":
        raise HTTPException(403, "Admin access required")
    return user


def make_require_admin(get_user_dep):
    """Factory returning a FastAPI dependency that enforces admin role.

    Usage::

        from mees_shared.auth import get_current_user, make_require_admin
        _get_user = get_current_user(settings.auth_enabled)
        require_admin = make_require_admin(_get_user)
    """

    def _require_admin(user: CurrentUser = Depends(get_user_dep)) -> CurrentUser:
        return require_admin(user)

    return _require_admin
