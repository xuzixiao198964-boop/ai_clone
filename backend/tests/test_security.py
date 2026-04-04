from datetime import datetime, timedelta

import pytest
from jose import jwt

from app.config import settings
from app.schemas import AppException
from app.security import (
    ALGORITHM,
    create_access_token,
    create_refresh_token,
    decode_token,
    hash_password,
    verify_password,
)


async def test_hash_and_verify_password():
    hashed = hash_password("mypassword")
    assert hashed != "mypassword"
    assert verify_password("mypassword", hashed)


async def test_verify_wrong_password():
    hashed = hash_password("mypassword")
    assert not verify_password("wrongpassword", hashed)


async def test_create_and_decode_access_token():
    token = create_access_token("user-123", "user")
    payload = decode_token(token)
    assert payload["sub"] == "user-123"
    assert payload["role"] == "user"
    assert payload["type"] == "access"


async def test_create_and_decode_refresh_token():
    token = create_refresh_token("user-456")
    payload = decode_token(token)
    assert payload["sub"] == "user-456"
    assert payload["type"] == "refresh"


async def test_decode_expired_token():
    expired_payload = {
        "sub": "user-123",
        "role": "user",
        "exp": datetime.utcnow() - timedelta(hours=1),
        "type": "access",
    }
    token = jwt.encode(expired_payload, settings.SECRET_KEY, algorithm=ALGORITHM)
    with pytest.raises(AppException) as exc_info:
        decode_token(token)
    assert exc_info.value.status_code == 401


async def test_decode_token_missing_sub():
    payload = {
        "role": "user",
        "exp": datetime.utcnow() + timedelta(hours=1),
        "type": "access",
    }
    token = jwt.encode(payload, settings.SECRET_KEY, algorithm=ALGORITHM)
    with pytest.raises(AppException) as exc_info:
        decode_token(token)
    assert exc_info.value.status_code == 401


async def test_decode_invalid_token():
    with pytest.raises(AppException) as exc_info:
        decode_token("completely-invalid-token-string")
    assert exc_info.value.status_code == 401
