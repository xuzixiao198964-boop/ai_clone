from datetime import datetime

from sqlalchemy.ext.asyncio import AsyncSession

from app.models import User
from app.schemas import AppException, ChangePasswordRequest, UserUpdateRequest
from app.security import hash_password, verify_password


class UserService:
    @staticmethod
    async def get_profile(db: AsyncSession, user: User) -> User:
        return user

    @staticmethod
    async def update_profile(db: AsyncSession, user: User, data: UserUpdateRequest) -> User:
        for key, value in data.model_dump(exclude_unset=True).items():
            setattr(user, key, value)
        user.updated_at = datetime.utcnow()
        await db.commit()
        await db.refresh(user)
        return user

    @staticmethod
    async def change_password(db: AsyncSession, user: User, data: ChangePasswordRequest) -> None:
        if not verify_password(data.old_password, user.password_hash):
            raise AppException(code=40004, message="Old password is incorrect")
        user.password_hash = hash_password(data.new_password)
        user.updated_at = datetime.utcnow()
        await db.commit()

    @staticmethod
    async def complete_onboarding(db: AsyncSession, user: User) -> None:
        user.onboarding_completed = True
        user.updated_at = datetime.utcnow()
        await db.commit()

    @staticmethod
    async def deactivate(db: AsyncSession, user: User) -> None:
        user.status = "deactivated"
        user.updated_at = datetime.utcnow()
        await db.commit()
