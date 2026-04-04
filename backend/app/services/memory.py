from datetime import datetime

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Memory
from app.schemas import AppException, MemoryCreate, MemorySearch, MemoryUpdate


class MemoryService:
    @staticmethod
    async def create(db: AsyncSession, user_id: str, data: MemoryCreate) -> Memory:
        memory = Memory(user_id=user_id, **data.model_dump())
        db.add(memory)
        await db.commit()
        await db.refresh(memory)
        return memory

    @staticmethod
    async def list_all(db: AsyncSession, user_id: str) -> list[Memory]:
        result = await db.execute(
            select(Memory)
            .where(Memory.user_id == user_id)
            .order_by(Memory.created_at.desc())
        )
        return list(result.scalars().all())

    @staticmethod
    async def get_by_id(db: AsyncSession, user_id: str, memory_id: str) -> Memory:
        result = await db.execute(
            select(Memory).where(Memory.id == memory_id, Memory.user_id == user_id)
        )
        memory = result.scalar_one_or_none()
        if not memory:
            raise AppException(code=40401, message="Memory not found", status_code=404)
        return memory

    @staticmethod
    async def update(
        db: AsyncSession, user_id: str, memory_id: str, data: MemoryUpdate
    ) -> Memory:
        memory = await MemoryService.get_by_id(db, user_id, memory_id)
        for key, value in data.model_dump(exclude_unset=True).items():
            setattr(memory, key, value)
        memory.updated_at = datetime.utcnow()
        await db.commit()
        await db.refresh(memory)
        return memory

    @staticmethod
    async def delete(db: AsyncSession, user_id: str, memory_id: str) -> None:
        memory = await MemoryService.get_by_id(db, user_id, memory_id)
        await db.delete(memory)
        await db.commit()

    @staticmethod
    async def search(db: AsyncSession, user_id: str, data: MemorySearch) -> list[Memory]:
        stmt = select(Memory).where(
            Memory.user_id == user_id,
            Memory.content.ilike(f"%{data.query}%"),
        )
        if data.memory_type:
            stmt = stmt.where(Memory.memory_type == data.memory_type)
        stmt = stmt.limit(data.limit)
        result = await db.execute(stmt)
        return list(result.scalars().all())
