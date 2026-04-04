from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import User
from app.schemas import AppException, LoginRequest, RegisterRequest
from app.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    hash_password,
    verify_password,
)


class AuthService:
    @staticmethod
    async def register(db: AsyncSession, data: RegisterRequest) -> User:
        result = await db.execute(select(User).where(User.username == data.username))
        if result.scalar_one_or_none():
            raise AppException(code=40001, message="Username already registered")

        user = User(
            username=data.username,
            password_hash=hash_password(data.password),
            nickname=data.nickname or "",
        )
        db.add(user)
        await db.commit()
        await db.refresh(user)
        return user

    @staticmethod
    async def login(db: AsyncSession, data: LoginRequest) -> tuple[User, str, str]:
        result = await db.execute(select(User).where(User.username == data.username))
        user = result.scalar_one_or_none()
        if not user or not verify_password(data.password, user.password_hash):
            raise AppException(code=40002, message="Invalid username or password", status_code=401)
        if user.status != "active":
            raise AppException(code=40003, message="Account is not active", status_code=403)

        access = create_access_token(user.id, user.role)
        refresh = create_refresh_token(user.id)
        return user, access, refresh

    @staticmethod
    async def refresh_token(db: AsyncSession, token: str) -> tuple[str, str]:
        payload = decode_token(token)
        if payload.get("type") != "refresh":
            raise AppException(code=40104, message="Invalid refresh token", status_code=401)

        user_id = payload["sub"]
        result = await db.execute(select(User).where(User.id == user_id))
        user = result.scalar_one_or_none()
        if not user:
            raise AppException(code=40102, message="User not found", status_code=401)

        access = create_access_token(user.id, user.role)
        refresh = create_refresh_token(user.id)
        return access, refresh
