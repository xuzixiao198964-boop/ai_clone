from datetime import datetime, timedelta

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import EmotionRecord

POSITIVE_KEYWORDS = ["happy", "joy", "love", "great", "wonderful", "amazing", "excited",
                     "高兴", "开心", "快乐", "喜欢", "爱", "好", "棒", "优秀", "感谢"]
NEGATIVE_KEYWORDS = ["sad", "angry", "hate", "terrible", "awful", "depressed", "anxious",
                     "难过", "伤心", "生气", "讨厌", "恨", "差", "糟糕", "焦虑", "害怕"]


class EmotionService:
    @staticmethod
    def analyze_text(text: str) -> dict:
        text_lower = text.lower()
        positive_count = sum(1 for kw in POSITIVE_KEYWORDS if kw in text_lower)
        negative_count = sum(1 for kw in NEGATIVE_KEYWORDS if kw in text_lower)
        total = positive_count + negative_count

        if total == 0:
            return {
                "emotion_type": "neutral",
                "intensity": 0.3,
                "confidence": 0.5,
                "trigger": None,
            }

        if positive_count > negative_count:
            return {
                "emotion_type": "positive",
                "intensity": min(1.0, positive_count / max(total, 1) * 0.8),
                "confidence": min(1.0, total / 5.0),
                "trigger": text[:200] if len(text) > 10 else None,
            }

        return {
            "emotion_type": "negative",
            "intensity": min(1.0, negative_count / max(total, 1) * 0.8),
            "confidence": min(1.0, total / 5.0),
            "trigger": text[:200] if len(text) > 10 else None,
        }

    @staticmethod
    async def create_record(
        db: AsyncSession,
        user_id: str,
        emotion_type: str,
        intensity: float,
        confidence: float,
        trigger: str | None = None,
        conversation_id: str | None = None,
    ) -> EmotionRecord:
        record = EmotionRecord(
            user_id=user_id,
            emotion_type=emotion_type,
            intensity=intensity,
            confidence=confidence,
            trigger=trigger,
            conversation_id=conversation_id,
        )
        db.add(record)
        await db.commit()
        await db.refresh(record)
        return record

    @staticmethod
    async def get_trend(
        db: AsyncSession, user_id: str, days: int = 7
    ) -> list[EmotionRecord]:
        since = datetime.utcnow() - timedelta(days=days)
        result = await db.execute(
            select(EmotionRecord)
            .where(EmotionRecord.user_id == user_id, EmotionRecord.created_at >= since)
            .order_by(EmotionRecord.created_at.asc())
        )
        return list(result.scalars().all())

    @staticmethod
    async def list_records(db: AsyncSession, user_id: str) -> list[EmotionRecord]:
        result = await db.execute(
            select(EmotionRecord)
            .where(EmotionRecord.user_id == user_id)
            .order_by(EmotionRecord.created_at.desc())
        )
        return list(result.scalars().all())
