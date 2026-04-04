from datetime import datetime

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import KnowledgeEvent, KnowledgeOpinion, KnowledgePerson, KnowledgePreference
from app.schemas import (
    AppException,
    EventCreate,
    EventUpdate,
    OpinionCreate,
    OpinionUpdate,
    PersonCreate,
    PersonUpdate,
    PreferenceCreate,
    PreferenceUpdate,
)


class KnowledgeService:
    # ── Persons ───────────────────────────────────────────────────────

    @staticmethod
    async def create_person(db: AsyncSession, user_id: str, data: PersonCreate) -> KnowledgePerson:
        person = KnowledgePerson(user_id=user_id, **data.model_dump())
        db.add(person)
        await db.commit()
        await db.refresh(person)
        return person

    @staticmethod
    async def list_persons(db: AsyncSession, user_id: str) -> list[KnowledgePerson]:
        result = await db.execute(
            select(KnowledgePerson)
            .where(KnowledgePerson.user_id == user_id)
            .order_by(KnowledgePerson.created_at.desc())
        )
        return list(result.scalars().all())

    @staticmethod
    async def get_person(db: AsyncSession, user_id: str, person_id: str) -> KnowledgePerson:
        result = await db.execute(
            select(KnowledgePerson).where(
                KnowledgePerson.id == person_id, KnowledgePerson.user_id == user_id
            )
        )
        person = result.scalar_one_or_none()
        if not person:
            raise AppException(code=40401, message="Person not found", status_code=404)
        return person

    @staticmethod
    async def update_person(
        db: AsyncSession, user_id: str, person_id: str, data: PersonUpdate
    ) -> KnowledgePerson:
        person = await KnowledgeService.get_person(db, user_id, person_id)
        for key, value in data.model_dump(exclude_unset=True).items():
            setattr(person, key, value)
        person.updated_at = datetime.utcnow()
        await db.commit()
        await db.refresh(person)
        return person

    @staticmethod
    async def delete_person(db: AsyncSession, user_id: str, person_id: str) -> None:
        person = await KnowledgeService.get_person(db, user_id, person_id)
        await db.delete(person)
        await db.commit()

    # ── Events ────────────────────────────────────────────────────────

    @staticmethod
    async def create_event(db: AsyncSession, user_id: str, data: EventCreate) -> KnowledgeEvent:
        event = KnowledgeEvent(user_id=user_id, **data.model_dump())
        db.add(event)
        await db.commit()
        await db.refresh(event)
        return event

    @staticmethod
    async def list_events(db: AsyncSession, user_id: str) -> list[KnowledgeEvent]:
        result = await db.execute(
            select(KnowledgeEvent)
            .where(KnowledgeEvent.user_id == user_id)
            .order_by(KnowledgeEvent.created_at.desc())
        )
        return list(result.scalars().all())

    @staticmethod
    async def get_event(db: AsyncSession, user_id: str, event_id: str) -> KnowledgeEvent:
        result = await db.execute(
            select(KnowledgeEvent).where(
                KnowledgeEvent.id == event_id, KnowledgeEvent.user_id == user_id
            )
        )
        event = result.scalar_one_or_none()
        if not event:
            raise AppException(code=40401, message="Event not found", status_code=404)
        return event

    @staticmethod
    async def update_event(
        db: AsyncSession, user_id: str, event_id: str, data: EventUpdate
    ) -> KnowledgeEvent:
        event = await KnowledgeService.get_event(db, user_id, event_id)
        for key, value in data.model_dump(exclude_unset=True).items():
            setattr(event, key, value)
        await db.commit()
        await db.refresh(event)
        return event

    @staticmethod
    async def delete_event(db: AsyncSession, user_id: str, event_id: str) -> None:
        event = await KnowledgeService.get_event(db, user_id, event_id)
        await db.delete(event)
        await db.commit()

    # ── Preferences ───────────────────────────────────────────────────

    @staticmethod
    async def create_preference(
        db: AsyncSession, user_id: str, data: PreferenceCreate
    ) -> KnowledgePreference:
        pref = KnowledgePreference(user_id=user_id, **data.model_dump())
        db.add(pref)
        await db.commit()
        await db.refresh(pref)
        return pref

    @staticmethod
    async def list_preferences(db: AsyncSession, user_id: str) -> list[KnowledgePreference]:
        result = await db.execute(
            select(KnowledgePreference)
            .where(KnowledgePreference.user_id == user_id)
            .order_by(KnowledgePreference.created_at.desc())
        )
        return list(result.scalars().all())

    @staticmethod
    async def get_preference(
        db: AsyncSession, user_id: str, pref_id: str
    ) -> KnowledgePreference:
        result = await db.execute(
            select(KnowledgePreference).where(
                KnowledgePreference.id == pref_id, KnowledgePreference.user_id == user_id
            )
        )
        pref = result.scalar_one_or_none()
        if not pref:
            raise AppException(code=40401, message="Preference not found", status_code=404)
        return pref

    @staticmethod
    async def update_preference(
        db: AsyncSession, user_id: str, pref_id: str, data: PreferenceUpdate
    ) -> KnowledgePreference:
        pref = await KnowledgeService.get_preference(db, user_id, pref_id)
        for key, value in data.model_dump(exclude_unset=True).items():
            setattr(pref, key, value)
        pref.updated_at = datetime.utcnow()
        await db.commit()
        await db.refresh(pref)
        return pref

    @staticmethod
    async def delete_preference(db: AsyncSession, user_id: str, pref_id: str) -> None:
        pref = await KnowledgeService.get_preference(db, user_id, pref_id)
        await db.delete(pref)
        await db.commit()

    # ── Opinions ──────────────────────────────────────────────────────

    @staticmethod
    async def create_opinion(
        db: AsyncSession, user_id: str, data: OpinionCreate
    ) -> KnowledgeOpinion:
        opinion = KnowledgeOpinion(user_id=user_id, **data.model_dump())
        db.add(opinion)
        await db.commit()
        await db.refresh(opinion)
        return opinion

    @staticmethod
    async def list_opinions(db: AsyncSession, user_id: str) -> list[KnowledgeOpinion]:
        result = await db.execute(
            select(KnowledgeOpinion)
            .where(KnowledgeOpinion.user_id == user_id)
            .order_by(KnowledgeOpinion.created_at.desc())
        )
        return list(result.scalars().all())

    @staticmethod
    async def get_opinion(
        db: AsyncSession, user_id: str, opinion_id: str
    ) -> KnowledgeOpinion:
        result = await db.execute(
            select(KnowledgeOpinion).where(
                KnowledgeOpinion.id == opinion_id, KnowledgeOpinion.user_id == user_id
            )
        )
        opinion = result.scalar_one_or_none()
        if not opinion:
            raise AppException(code=40401, message="Opinion not found", status_code=404)
        return opinion

    @staticmethod
    async def update_opinion(
        db: AsyncSession, user_id: str, opinion_id: str, data: OpinionUpdate
    ) -> KnowledgeOpinion:
        opinion = await KnowledgeService.get_opinion(db, user_id, opinion_id)
        for key, value in data.model_dump(exclude_unset=True).items():
            setattr(opinion, key, value)
        opinion.updated_at = datetime.utcnow()
        await db.commit()
        await db.refresh(opinion)
        return opinion

    @staticmethod
    async def delete_opinion(db: AsyncSession, user_id: str, opinion_id: str) -> None:
        opinion = await KnowledgeService.get_opinion(db, user_id, opinion_id)
        await db.delete(opinion)
        await db.commit()
