from datetime import datetime

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import (
    GrowthSnapshot,
    KnowledgeEvent,
    KnowledgeOpinion,
    KnowledgePerson,
    KnowledgePreference,
    Memory,
    PersonalityProfile,
    TimeCapsule,
)
from app.schemas import AppException, CapsuleCreate, SnapshotCreate


class GrowthService:
    @staticmethod
    async def create_snapshot(
        db: AsyncSession, user_id: str, data: SnapshotCreate
    ) -> GrowthSnapshot:
        profile_result = await db.execute(
            select(PersonalityProfile).where(PersonalityProfile.user_id == user_id)
        )
        profile = profile_result.scalar_one_or_none()

        memory_count_result = await db.execute(
            select(func.count()).select_from(Memory).where(Memory.user_id == user_id)
        )
        memory_count = memory_count_result.scalar() or 0

        knowledge_count = 0
        for model in (KnowledgePerson, KnowledgeEvent, KnowledgePreference, KnowledgeOpinion):
            result = await db.execute(
                select(func.count()).select_from(model).where(model.user_id == user_id)
            )
            knowledge_count += result.scalar() or 0

        snapshot = GrowthSnapshot(
            user_id=user_id,
            label=data.label,
            personality_data=profile.dimensions if profile else None,
            memory_count=memory_count,
            knowledge_count=knowledge_count,
        )
        db.add(snapshot)
        await db.commit()
        await db.refresh(snapshot)
        return snapshot

    @staticmethod
    async def list_snapshots(db: AsyncSession, user_id: str) -> list[GrowthSnapshot]:
        result = await db.execute(
            select(GrowthSnapshot)
            .where(GrowthSnapshot.user_id == user_id)
            .order_by(GrowthSnapshot.created_at.desc())
        )
        return list(result.scalars().all())

    @staticmethod
    async def create_capsule(
        db: AsyncSession, user_id: str, data: CapsuleCreate
    ) -> TimeCapsule:
        capsule = TimeCapsule(
            user_id=user_id,
            content=data.content,
            capsule_type=data.capsule_type or "self",
            target_person=data.target_person,
            unlock_date=data.unlock_date,
        )
        db.add(capsule)
        await db.commit()
        await db.refresh(capsule)
        return capsule

    @staticmethod
    async def list_capsules(db: AsyncSession, user_id: str) -> list[TimeCapsule]:
        result = await db.execute(
            select(TimeCapsule)
            .where(TimeCapsule.user_id == user_id)
            .order_by(TimeCapsule.created_at.desc())
        )
        return list(result.scalars().all())

    @staticmethod
    async def unlock_capsule(
        db: AsyncSession, user_id: str, capsule_id: str
    ) -> TimeCapsule:
        result = await db.execute(
            select(TimeCapsule).where(
                TimeCapsule.id == capsule_id, TimeCapsule.user_id == user_id
            )
        )
        capsule = result.scalar_one_or_none()
        if not capsule:
            raise AppException(code=40401, message="Capsule not found", status_code=404)

        if capsule.is_unlocked:
            raise AppException(code=40005, message="Capsule is already unlocked")

        if capsule.unlock_date > datetime.utcnow():
            raise AppException(code=40006, message="Capsule unlock date has not arrived yet")

        capsule.is_unlocked = True
        await db.commit()
        await db.refresh(capsule)
        return capsule

    @staticmethod
    async def get_archive(db: AsyncSession, user_id: str) -> dict:
        snapshots = await GrowthService.list_snapshots(db, user_id)

        personality_changes: list[dict] = []
        for i in range(1, len(snapshots)):
            older = snapshots[i]
            newer = snapshots[i - 1]
            if older.personality_data and newer.personality_data:
                diff = {}
                for key in newer.personality_data:
                    old_val = older.personality_data.get(key, 0)
                    new_val = newer.personality_data.get(key, 0)
                    if old_val != new_val:
                        diff[key] = {"from": old_val, "to": new_val}
                if diff:
                    personality_changes.append({
                        "from_label": older.label,
                        "to_label": newer.label,
                        "changes": diff,
                    })

        return {"snapshots": snapshots, "personality_changes": personality_changes}
