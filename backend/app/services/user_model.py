"""
用户性格模型管理服务
负责整合MBTI测试结果、用户行为数据，生成和更新完整的性格模型
"""
from datetime import datetime
from typing import Optional

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import (
    PersonalityProfile,
    User,
    Memory,
    KnowledgePerson,
    EmotionRecord,
    Message,
    Conversation,
)


class UserModelService:
    """用户性格模型服务"""

    @staticmethod
    async def generate_complete_model(db: AsyncSession, user_id: str) -> dict:
        """
        生成用户的完整性格模型
        整合MBTI结果、记忆、知识库、情感等多维度数据
        """
        # 获取性格档案
        result = await db.execute(
            select(PersonalityProfile).where(PersonalityProfile.user_id == user_id)
        )
        profile = result.scalar_one_or_none()

        if not profile:
            # 创建默认档案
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

        # 获取用户统计数据
        memory_count = await db.scalar(
            select(func.count()).select_from(Memory).where(Memory.user_id == user_id)
        )
        knowledge_count = await db.scalar(
            select(func.count()).select_from(KnowledgePerson).where(KnowledgePerson.user_id == user_id)
        )
        emotion_count = await db.scalar(
            select(func.count()).select_from(EmotionRecord).where(EmotionRecord.user_id == user_id)
        )
        message_count = await db.scalar(
            select(func.count())
            .select_from(Message)
            .join(Conversation, Message.conversation_id == Conversation.id)
            .where(Conversation.user_id == user_id)
            .where(Message.role == "user")
        )

        # 构建完整模型
        model = {
            "user_id": user_id,
            "personality": {
                "mbti_type": profile.dimensions.get("mbti_type", "未测试"),
                "big_five": {
                    "openness": profile.dimensions.get("openness", 0.5),
                    "conscientiousness": profile.dimensions.get("conscientiousness", 0.5),
                    "extraversion": profile.dimensions.get("extraversion", 0.5),
                    "agreeableness": profile.dimensions.get("agreeableness", 0.5),
                    "neuroticism": profile.dimensions.get("neuroticism", 0.5),
                },
                "core_tags": profile.core_tags,
                "version": profile.version,
            },
            "data_richness": {
                "memory_count": memory_count or 0,
                "knowledge_count": knowledge_count or 0,
                "emotion_count": emotion_count or 0,
                "message_count": message_count or 0,
                "total_interactions": (memory_count or 0)
                + (knowledge_count or 0)
                + (emotion_count or 0)
                + (message_count or 0),
            },
            "model_completeness": UserModelService._calculate_completeness(
                profile, memory_count, knowledge_count, emotion_count, message_count
            ),
            "last_updated": profile.updated_at.isoformat() if profile.updated_at else None,
            "created_at": profile.created_at.isoformat() if profile.created_at else None,
        }

        return model

    @staticmethod
    def _calculate_completeness(
        profile: PersonalityProfile,
        memory_count: int,
        knowledge_count: int,
        emotion_count: int,
        message_count: int,
    ) -> dict:
        """计算模型完整度"""
        scores = {
            "personality": 0.0,
            "memory": 0.0,
            "knowledge": 0.0,
            "emotion": 0.0,
            "interaction": 0.0,
        }

        # 性格完整度（MBTI测试完成度）
        if profile.dimensions and "mbti_type" in profile.dimensions:
            scores["personality"] = 1.0
        elif profile.dimensions:
            scores["personality"] = 0.5

        # 记忆完整度
        if memory_count:
            scores["memory"] = min(1.0, memory_count / 20)  # 20条记忆为满分

        # 知识库完整度
        if knowledge_count:
            scores["knowledge"] = min(1.0, knowledge_count / 10)  # 10个知识点为满分

        # 情感完整度
        if emotion_count:
            scores["emotion"] = min(1.0, emotion_count / 10)  # 10条情感记录为满分

        # 交互完整度
        if message_count:
            scores["interaction"] = min(1.0, message_count / 50)  # 50条消息为满分

        # 总体完整度
        overall = sum(scores.values()) / len(scores)

        return {
            "overall": round(overall, 2),
            "details": {k: round(v, 2) for k, v in scores.items()},
        }

    @staticmethod
    async def update_model_from_mbti(
        db: AsyncSession, user_id: str, mbti_result: dict
    ) -> PersonalityProfile:
        """
        根据MBTI测试结果更新用户性格模型
        """
        result = await db.execute(
            select(PersonalityProfile).where(PersonalityProfile.user_id == user_id)
        )
        profile = result.scalar_one_or_none()

        if not profile:
            profile = PersonalityProfile(
                user_id=user_id,
                dimensions={},
                core_tags="",
            )
            db.add(profile)

        # 更新MBTI结果和Big Five映射
        profile.dimensions = {
            "mbti_type": mbti_result["type"],
            "mbti_scores": mbti_result["scores"],
            "openness": mbti_result["big_five"]["openness"],
            "conscientiousness": mbti_result["big_five"]["conscientiousness"],
            "extraversion": mbti_result["big_five"]["extraversion"],
            "agreeableness": mbti_result["big_five"]["agreeableness"],
            "neuroticism": mbti_result["big_five"]["neuroticism"],
            "description": mbti_result["description"],
        }
        profile.core_tags = mbti_result["type"]
        profile.version += 1
        profile.updated_at = datetime.utcnow()

        await db.commit()
        await db.refresh(profile)

        return profile

    @staticmethod
    async def update_model_from_interaction(
        db: AsyncSession, user_id: str, interaction_data: dict
    ) -> None:
        """
        根据用户交互数据微调性格模型
        在聊天、记忆添加等交互中逐步完善模型
        """
        result = await db.execute(
            select(PersonalityProfile).where(PersonalityProfile.user_id == user_id)
        )
        profile = result.scalar_one_or_none()

        if not profile:
            return

        # 根据交互类型微调性格参数
        interaction_type = interaction_data.get("type")
        adjustments = {}

        if interaction_type == "chat":
            # 分析聊天内容，微调外向性
            message_length = interaction_data.get("message_length", 0)
            if message_length > 100:
                adjustments["extraversion"] = 0.01  # 长消息倾向外向

        elif interaction_type == "memory":
            # 添加记忆倾向于高开放性
            adjustments["openness"] = 0.01

        elif interaction_type == "emotion":
            # 情感记录倾向于高神经质
            emotion_valence = interaction_data.get("valence", 0.5)
            if emotion_valence < 0.4:
                adjustments["neuroticism"] = 0.01

        # 应用微调（小幅度调整，避免过度偏移）
        if adjustments and profile.dimensions:
            for key, delta in adjustments.items():
                current = profile.dimensions.get(key, 0.5)
                profile.dimensions[key] = max(0.0, min(1.0, current + delta))

            profile.updated_at = datetime.utcnow()
            await db.commit()

    @staticmethod
    async def save_model_snapshot(
        db: AsyncSession, user_id: str, trigger: str
    ) -> dict:
        """
        保存用户模型快照
        在关键节点（完成引导、更新记忆等）保存模型状态
        """
        model = await UserModelService.generate_complete_model(db, user_id)

        # 添加快照元数据
        snapshot = {
            **model,
            "snapshot_trigger": trigger,
            "snapshot_time": datetime.utcnow().isoformat(),
        }

        # 这里可以扩展：将快照存储到专门的表或文件系统
        # 目前返回快照数据，可由调用方决定如何持久化

        return snapshot

    @staticmethod
    async def get_model_evolution(
        db: AsyncSession, user_id: str
    ) -> dict:
        """
        获取用户模型演化历史
        展示性格模型随时间的变化趋势
        """
        result = await db.execute(
            select(PersonalityProfile).where(PersonalityProfile.user_id == user_id)
        )
        profile = result.scalar_one_or_none()

        if not profile:
            return {"evolution": [], "current_version": 0}

        # 这里可以扩展：从快照表中读取历史数据
        # 目前返回当前版本信息
        return {
            "current_version": profile.version,
            "last_updated": profile.updated_at.isoformat() if profile.updated_at else None,
            "mbti_type": profile.dimensions.get("mbti_type", "未测试"),
            "evolution": [],  # 未来可以添加历史快照
        }
