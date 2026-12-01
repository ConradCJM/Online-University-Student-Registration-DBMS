"""Password hashing, session tokens and role guards."""
import os
import secrets
from datetime import datetime, timedelta, timezone

import jwt
from argon2 import PasswordHasher
from fastapi import Cookie, Depends, HTTPException

COOKIE_NAME = "session"
TOKEN_HOURS = 8

_hasher = PasswordHasher()


def _secret() -> str:
    # Read lazily so the .env file (loaded by Connection) is already in place.
    return os.getenv("JWT_SECRET", "dev-secret-change-me")


def hash_password(password: str) -> str:
    return _hasher.hash(password)


def verify_password(password_hash: str, password: str) -> bool:
    try:
        return _hasher.verify(password_hash, password)
    except Exception:
        return False


def check_password(stored: str, password: str) -> tuple[bool, str | None]:
    """Check a login attempt against whatever is stored for the account.

    Returns (ok, new_hash). Accounts created by hand may still hold a plain-text
    password; when one matches, new_hash is its replacement so the caller can save
    it and the plain-text value disappears from the database after the first login.
    """
    if stored.startswith("$argon2"):
        return verify_password(stored, password), None
    if secrets.compare_digest(stored.encode(), password.encode()):
        return True, hash_password(password)
    return False, None


def create_token(account_id: str, role: str) -> str:
    payload = {
        "sub": account_id,
        "role": role,
        "exp": datetime.now(timezone.utc) + timedelta(hours=TOKEN_HOURS),
    }
    return jwt.encode(payload, _secret(), algorithm="HS256")


def current_user(session: str | None = Cookie(default=None)) -> dict:
    if not session:
        raise HTTPException(status_code=401, detail="Not authenticated")
    try:
        return jwt.decode(session, _secret(), algorithms=["HS256"])
    except jwt.PyJWTError:
        raise HTTPException(status_code=401, detail="Session expired, please log in again")


def require_student(user: dict = Depends(current_user)) -> dict:
    if user.get("role") != "student":
        raise HTTPException(status_code=403, detail="Students only")
    return user


def require_admin(user: dict = Depends(current_user)) -> dict:
    if user.get("role") != "admin":
        raise HTTPException(status_code=403, detail="Admins only")
    return user
