from datetime import datetime

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import ProactiveMessage, ProactiveRule
from app.schemas import AppException, ProactiveSettingsUpdate


class ProactiveService:
    @staticmethod
    async def list_rules(db: AsyncSession, user_id: str) -> list[ProactiveRule]:
        result = await db.execute(
            select(ProactiveRule)
            .where(ProactiveRule.user_id == user_id)
            .order_by(ProactiveRule.created_at.desc())
        )
        return list(result.scalars().all())

    @staticmethod
    async def create_rule(
        db: AsyncSession, user_id: str, data: ProactiveSettingsUpdate
    ) -> ProactiveRule:
        rule = ProactiveRule(
            user_id=user_id,
            rule_type=data.rule_type,
            config=data.config,
            is_active=data.is_active if data.is_active is not None else True,
        )
        db.add(rule)
        await db.commit()
        await db.refresh(rule)
        return rule

    @staticmethod
    async def _get_rule(db: AsyncSession, user_id: str, rule_id: str) -> ProactiveRule:
        result = await db.execute(
            select(ProactiveRule).where(
                ProactiveRule.id == rule_id, ProactiveRule.user_id == user_id
            )
        )
        rule = result.scalar_one_or_none()
        if not rule:
            raise AppException(code=40401, message="Proactive rule not found", status_code=404)
        return rule

    @staticmethod
    async def update_rule(
        db: AsyncSession, user_id: str, rule_id: str, data: ProactiveSettingsUpdate
    ) -> ProactiveRule:
        rule = await ProactiveService._get_rule(db, user_id, rule_id)
        for key, value in data.model_dump(exclude_unset=True).items():
            setattr(rule, key, value)
        rule.updated_at = datetime.utcnow()
        await db.commit()
        await db.refresh(rule)
        return rule

    @staticmethod
    async def delete_rule(db: AsyncSession, user_id: str, rule_id: str) -> None:
        rule = await ProactiveService._get_rule(db, user_id, rule_id)
        await db.delete(rule)
        await db.commit()

    @staticmethod
    async def list_messages(db: AsyncSession, user_id: str) -> list[ProactiveMessage]:
        result = await db.execute(
            select(ProactiveMessage)
            .where(ProactiveMessage.user_id == user_id)
            .order_by(ProactiveMessage.created_at.desc())
        )
        return list(result.scalars().all())
