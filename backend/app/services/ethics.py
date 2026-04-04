from datetime import datetime

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import DigitalWill, Heir
from app.schemas import AppException, HeirCreate, HeirUpdate, WillUpdate


class EthicsService:
    @staticmethod
    async def get_will(db: AsyncSession, user_id: str) -> DigitalWill | None:
        result = await db.execute(
            select(DigitalWill).where(DigitalWill.user_id == user_id)
        )
        return result.scalar_one_or_none()

    @staticmethod
    async def create_or_update_will(
        db: AsyncSession, user_id: str, data: WillUpdate
    ) -> DigitalWill:
        result = await db.execute(
            select(DigitalWill).where(DigitalWill.user_id == user_id)
        )
        will = result.scalar_one_or_none()

        if will:
            for key, value in data.model_dump(exclude_unset=True).items():
                setattr(will, key, value)
            will.updated_at = datetime.utcnow()
        else:
            will = DigitalWill(user_id=user_id, **data.model_dump())
            db.add(will)

        await db.commit()
        await db.refresh(will)
        return will

    @staticmethod
    async def list_heirs(db: AsyncSession, user_id: str) -> list[Heir]:
        result = await db.execute(
            select(Heir)
            .where(Heir.user_id == user_id)
            .order_by(Heir.priority.asc())
        )
        return list(result.scalars().all())

    @staticmethod
    async def add_heir(db: AsyncSession, user_id: str, data: HeirCreate) -> Heir:
        will = await EthicsService.get_will(db, user_id)
        if not will:
            raise AppException(code=40007, message="Digital will must be created first")

        heir = Heir(
            user_id=user_id,
            will_id=will.id,
            name=data.name,
            contact=data.contact,
            access_level=data.access_level or "normal",
            priority=data.priority or 1,
        )
        db.add(heir)
        await db.commit()
        await db.refresh(heir)
        return heir

    @staticmethod
    async def _get_heir(db: AsyncSession, user_id: str, heir_id: str) -> Heir:
        result = await db.execute(
            select(Heir).where(Heir.id == heir_id, Heir.user_id == user_id)
        )
        heir = result.scalar_one_or_none()
        if not heir:
            raise AppException(code=40401, message="Heir not found", status_code=404)
        return heir

    @staticmethod
    async def update_heir(
        db: AsyncSession, user_id: str, heir_id: str, data: HeirUpdate
    ) -> Heir:
        heir = await EthicsService._get_heir(db, user_id, heir_id)
        for key, value in data.model_dump(exclude_unset=True).items():
            setattr(heir, key, value)
        await db.commit()
        await db.refresh(heir)
        return heir

    @staticmethod
    async def remove_heir(db: AsyncSession, user_id: str, heir_id: str) -> None:
        heir = await EthicsService._get_heir(db, user_id, heir_id)
        await db.delete(heir)
        await db.commit()
