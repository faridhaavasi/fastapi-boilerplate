from datetime import datetime, timedelta, timezone

import jwt
from jwt import DecodeError, ExpiredSignatureError, InvalidSignatureError
from passlib.context import CryptContext

from app.core.config import settings

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(password: str) -> str:
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)


def _encode_token(payload: dict) -> str:
    return jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.ALGORITHM)


def _decode_token(token: str) -> dict:
    return jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])


def generate_access_token(
    user_id: int,
    expires_minutes: int | None = None,
) -> str:
    expires = expires_minutes or settings.ACCESS_TOKEN_EXPIRE_MINUTES
    now = datetime.now(timezone.utc)
    payload = {
        "type": "access",
        "user_id": user_id,
        "iat": now,
        "exp": now + timedelta(minutes=expires),
    }
    return _encode_token(payload)


def generate_refresh_token(
    user_id: int,
    expires_days: int | None = None,
) -> str:
    expires = expires_days or settings.REFRESH_TOKEN_EXPIRE_DAYS
    now = datetime.now(timezone.utc)
    payload = {
        "type": "refresh",
        "user_id": user_id,
        "iat": now,
        "exp": now + timedelta(days=expires),
    }
    return _encode_token(payload)


def generate_verify_token(
    user_id: int,
    expires_minutes: int | None = None,
) -> str:
    expires = expires_minutes or settings.VERIFY_TOKEN_EXPIRE_MINUTES
    now = datetime.now(timezone.utc)
    payload = {
        "type": "verify",
        "purpose": "verify_email",
        "user_id": user_id,
        "iat": now,
        "exp": now + timedelta(minutes=expires),
    }
    return _encode_token(payload)


def decode_access_token(token: str) -> dict:
    payload = _decode_token(token)
    if payload.get("type") != "access":
        raise InvalidSignatureError("Invalid token type")
    return payload


def decode_refresh_token(token: str) -> int:
    payload = _decode_token(token)
    if payload.get("type") != "refresh":
        raise InvalidSignatureError("Invalid token type")
    user_id = payload.get("user_id")
    if not user_id:
        raise DecodeError("user_id missing")
    return int(user_id)


def decode_verify_token(token: str) -> int:
    payload = _decode_token(token)
    if payload.get("type") != "verify" or payload.get("purpose") != "verify_email":
        raise InvalidSignatureError("Invalid token purpose")
    user_id = payload.get("user_id")
    if not user_id:
        raise DecodeError("user_id missing")
    return int(user_id)


__all__ = [
    "DecodeError",
    "ExpiredSignatureError",
    "InvalidSignatureError",
    "decode_access_token",
    "decode_refresh_token",
    "decode_verify_token",
    "generate_access_token",
    "generate_refresh_token",
    "generate_verify_token",
    "hash_password",
    "verify_password",
]
