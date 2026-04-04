import secrets
from datetime import datetime

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import ApiKey, AuditLog, User
from app.schemas import ApiKeyCreate, AppException
from app.security import hash_password


class AdminService:
    @staticmethod
    async def list_users(
        db: AsyncSession, skip: int = 0, limit: int = 20
    ) -> list[User]:
        result = await db.execute(
            select(User).order_by(User.created_at.desc()).offset(skip).limit(limit)
        )
        return list(result.scalars().all())

    @staticmethod
    async def get_user_detail(db: AsyncSession, user_id: str) -> User:
        result = await db.execute(select(User).where(User.id == user_id))
        user = result.scalar_one_or_none()
        if not user:
            raise AppException(code=40401, message="User not found", status_code=404)
        return user

    @staticmethod
    async def toggle_user_status(db: AsyncSession, user_id: str, status: str) -> User:
        user = await AdminService.get_user_detail(db, user_id)
        user.status = status
        user.updated_at = datetime.utcnow()
        await db.commit()
        await db.refresh(user)
        return user

    @staticmethod
    async def list_api_keys(db: AsyncSession) -> list[ApiKey]:
        result = await db.execute(
            select(ApiKey).order_by(ApiKey.created_at.desc())
        )
        return list(result.scalars().all())

    @staticmethod
    async def create_api_key(
        db: AsyncSession, user_id: str, data: ApiKeyCreate
    ) -> tuple[ApiKey, str]:
        raw_key = secrets.token_urlsafe(32)
        key = ApiKey(
            user_id=user_id,
            name=data.name,
            key_hash=hash_password(raw_key),
            permissions=data.permissions,
            expires_at=data.expires_at,
        )
        db.add(key)
        await db.commit()
        await db.refresh(key)
        return key, raw_key

    @staticmethod
    async def revoke_api_key(db: AsyncSession, key_id: str) -> None:
        result = await db.execute(select(ApiKey).where(ApiKey.id == key_id))
        key = result.scalar_one_or_none()
        if not key:
            raise AppException(code=40401, message="API key not found", status_code=404)
        key.is_active = False
        await db.commit()

    @staticmethod
    async def list_audit_logs(
        db: AsyncSession, skip: int = 0, limit: int = 50
    ) -> list[AuditLog]:
        result = await db.execute(
            select(AuditLog).order_by(AuditLog.created_at.desc()).offset(skip).limit(limit)
        )
        return list(result.scalars().all())

    @staticmethod
    async def create_audit_log(
        db: AsyncSession,
        user_id: str | None,
        action: str,
        resource_type: str,
        resource_id: str | None = None,
        detail: dict | None = None,
        ip_address: str | None = None,
    ) -> AuditLog:
        log = AuditLog(
            user_id=user_id,
            action=action,
            resource_type=resource_type,
            resource_id=resource_id,
            detail=detail,
            ip_address=ip_address,
        )
        db.add(log)
        await db.commit()
        await db.refresh(log)
        return log
