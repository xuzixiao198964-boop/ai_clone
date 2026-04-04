from datetime import datetime

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import PersonalityProfile, PersonalityScene
from app.schemas import (
    AppException,
    PersonalityProfileUpdate,
    PersonalitySceneCreate,
    PersonalitySceneUpdate,
    PersonalityTestSubmit,
)


class PersonalityService:
    @staticmethod
    def _calculate_dimensions(answers: list[dict]) -> dict:
        """Simple dimension calculation from test answers."""
        dimensions = {
            "openness": 0.5,
            "conscientiousness": 0.5,
            "extraversion": 0.5,
            "agreeableness": 0.5,
            "neuroticism": 0.5,
        }
        if not answers:
            return dimensions

        for answer in answers:
            dim = answer.get("dimension", "")
            score = answer.get("score", 3)
            if dim in dimensions:
                dimensions[dim] = max(0.0, min(1.0, score / 5.0))

        return dimensions

    @staticmethod
    async def submit_test(
        db: AsyncSession, user_id: str, data: PersonalityTestSubmit
    ) -> PersonalityProfile:
        dimensions = PersonalityService._calculate_dimensions(data.answers)
        tags = ",".join(
            k for k, v in dimensions.items() if v >= 0.6
        )

        result = await db.execute(
            select(PersonalityProfile).where(PersonalityProfile.user_id == user_id)
        )
        profile = result.scalar_one_or_none()

        if profile:
            profile.dimensions = dimensions
            profile.core_tags = tags
            profile.version += 1
            profile.updated_at = datetime.utcnow()
        else:
            profile = PersonalityProfile(
                user_id=user_id,
                dimensions=dimensions,
                core_tags=tags,
            )
            db.add(profile)

        await db.commit()
        await db.refresh(profile)
        return profile

    @staticmethod
    async def get_profile(db: AsyncSession, user_id: str) -> PersonalityProfile:
        result = await db.execute(
            select(PersonalityProfile).where(PersonalityProfile.user_id == user_id)
        )
        profile = result.scalar_one_or_none()
        if not profile:
            # 自动创建默认性格档案
            profile = PersonalityProfile(
                user_id=user_id,
                dimensions={
                    "openness": 0.5,
                    "conscientiousness": 0.5,
                    "extraversion": 0.5,
                    "agreeableness": 0.5,
                    "neuroticism": 0.5,
                },
                core_tags="",
            )
            db.add(profile)
            await db.commit()
            await db.refresh(profile)
        return profile

    @staticmethod
    async def update_profile(
        db: AsyncSession, user_id: str, data: PersonalityProfileUpdate
    ) -> PersonalityProfile:
        profile = await PersonalityService.get_profile(db, user_id)
        for key, value in data.model_dump(exclude_unset=True).items():
            setattr(profile, key, value)
        profile.updated_at = datetime.utcnow()
        await db.commit()
        await db.refresh(profile)
        return profile

    @staticmethod
    async def list_scenes(db: AsyncSession, user_id: str) -> list[PersonalityScene]:
        result = await db.execute(
            select(PersonalityScene)
            .where(PersonalityScene.user_id == user_id)
            .order_by(PersonalityScene.created_at.desc())
        )
        return list(result.scalars().all())

    @staticmethod
    async def create_scene(
        db: AsyncSession, user_id: str, data: PersonalitySceneCreate
    ) -> PersonalityScene:
        scene = PersonalityScene(
            user_id=user_id,
            scene_name=data.scene_name,
            config=data.config,
        )
        db.add(scene)
        await db.commit()
        await db.refresh(scene)
        return scene

    @staticmethod
    async def update_scene(
        db: AsyncSession, user_id: str, scene_id: str, data: PersonalitySceneUpdate
    ) -> PersonalityScene:
        result = await db.execute(
            select(PersonalityScene).where(
                PersonalityScene.id == scene_id, PersonalityScene.user_id == user_id
            )
        )
        scene = result.scalar_one_or_none()
        if not scene:
            raise AppException(code=40402, message="Scene not found", status_code=404)
        for key, value in data.model_dump(exclude_unset=True).items():
            setattr(scene, key, value)
        scene.updated_at = datetime.utcnow()
        await db.commit()
        await db.refresh(scene)
        return scene

    @staticmethod
    async def delete_scene(db: AsyncSession, user_id: str, scene_id: str) -> None:
        result = await db.execute(
            select(PersonalityScene).where(
                PersonalityScene.id == scene_id, PersonalityScene.user_id == user_id
            )
        )
        scene = result.scalar_one_or_none()
        if not scene:
            raise AppException(code=40402, message="Scene not found", status_code=404)
        await db.delete(scene)
        await db.commit()
