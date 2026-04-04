"""
引导流程对话式服务
支持记忆、知识库、情感等模块的AI对话引导
"""
from typing import Optional, Dict, Any, List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import attributes
from datetime import datetime
import json
import logging

from app.models import User, Memory, KnowledgePerson
from app.deps import get_llm
from app.llm import LLMProvider

logger = logging.getLogger(__name__)


class OnboardingGuideService:
    """引导流程对话式服务"""

    # 各模块的引导配置
    GUIDE_CONFIGS = {
        "memory": {
            "name": "记忆导入",
            "description": "记录重要的回忆和经历",
            "initial_prompt": "让我们开始记录你的重要记忆吧！你可以分享：\n• 童年的难忘经历\n• 重要的人生转折点\n• 印象深刻的旅行或事件\n\n请随意分享一段对你来说重要的记忆。",
            "required_fields": ["title", "content", "time_period"],
            "min_entries": 1,
            "validation_prompt": """分析用户输入是否包含记忆相关内容。
记忆应该包含：具体的事件、时间、地点、人物或感受。
如果用户输入不相关（如问候、闲聊、其他话题），返回 {"relevant": false, "reason": "原因"}
如果相关，提取信息并返回 {"relevant": true, "extracted": {"title": "标题", "content": "内容", "time_period": "时间段"}}
""",
        },
        "knowledge": {
            "name": "知识库",
            "description": "录入你认识的人、事件、喜好等",
            "initial_prompt": "现在让我们建立你的知识库！你可以告诉我：\n• 你认识的重要的人（家人、朋友、同事）\n• 你的兴趣爱好和专长\n• 你的观点和价值观\n\n请分享一些关于你自己的信息。",
            "required_fields": ["entity_type", "entity_name", "description"],
            "min_entries": 1,
            "validation_prompt": """分析用户输入是否包含知识库相关内容。
知识库应该包含：人物、事件、喜好、技能、观点等具体信息。
如果用户输入不相关，返回 {"relevant": false, "reason": "原因"}
如果相关，提取信息并返回 {"relevant": true, "extracted": {"entity_type": "类型(person/event/skill/preference)", "entity_name": "名称", "description": "描述"}}
""",
        },
        "emotions": {
            "name": "情感分析",
            "description": "了解你的情感模式",
            "initial_prompt": "让我们聊聊你的情感模式。系统会自动分析你的情感倾向，但你也可以主动分享：\n• 你通常的情绪状态\n• 什么事情会让你开心或难过\n• 你如何处理压力和负面情绪\n\n请分享一些关于你情感状态的信息。",
            "required_fields": ["emotion_type", "description"],
            "min_entries": 1,
            "validation_prompt": """分析用户输入是否包含情感相关内容。
情感内容应该包含：情绪状态、情感触发因素、情绪处理方式等。
如果用户输入不相关，返回 {"relevant": false, "reason": "原因"}
如果相关，提取信息并返回 {"relevant": true, "extracted": {"emotion_type": "情绪类型", "description": "描述"}}
""",
        },
        "growth": {
            "name": "成长追踪",
            "description": "记录你的成长目标和期望",
            "initial_prompt": "让我们设定一些成长目标！你可以分享：\n• 你希望在哪些方面成长\n• 你的短期和长期目标\n• 你想要改变或提升的地方\n\n请告诉我你的成长期望。",
            "required_fields": ["goal_type", "description"],
            "min_entries": 1,
            "validation_prompt": """分析用户输入是否包含成长目标相关内容。
成长内容应该包含：目标、期望、想要改变的方面等。
如果用户输入不相关，返回 {"relevant": false, "reason": "原因"}
如果相关，提取信息并返回 {"relevant": true, "extracted": {"goal_type": "目标类型", "description": "描述"}}
""",
        },
        "ethics": {
            "name": "伦理设置",
            "description": "设定数字遗嘱和数据处理偏好",
            "initial_prompt": "让我们讨论一下你对数字分身的期望。你可以考虑：\n• 你希望数字分身如何使用你的数据\n• 在什么情况下可以分享你的信息\n• 你对隐私和数据安全的关注\n\n请分享你的想法。",
            "required_fields": ["preference_type", "description"],
            "min_entries": 1,
            "validation_prompt": """分析用户输入是否包含伦理偏好相关内容。
伦理内容应该包含：数据使用偏好、隐私关注、分享意愿等。
如果用户输入不相关，返回 {"relevant": false, "reason": "原因"}
如果相关，提取信息并返回 {"relevant": true, "extracted": {"preference_type": "偏好类型", "description": "描述"}}
""",
        },
    }

    @staticmethod
    async def start_guide(
        db: AsyncSession, user_id: str, module: str
    ) -> Dict[str, Any]:
        """开始某个模块的引导"""
        if module not in OnboardingGuideService.GUIDE_CONFIGS:
            raise ValueError(f"Unknown module: {module}")

        config = OnboardingGuideService.GUIDE_CONFIGS[module]

        # 初始化引导会话（存储在User的metadata中）
        result = await db.execute(select(User).where(User.id == user_id))
        user = result.scalar_one_or_none()

        if not user:
            raise ValueError("User not found")

        # 使用user_metadata字段（已在模型中重命名）
        if not user.user_metadata:
            user.user_metadata = {}

        if "onboarding_guides" not in user.user_metadata:
            user.user_metadata["onboarding_guides"] = {}

        user.user_metadata["onboarding_guides"][module] = {
            "started_at": datetime.utcnow().isoformat(),
            "entries": [],
            "completed": False,
        }

        # 标记字段已修改
        attributes.flag_modified(user, 'user_metadata')

        await db.commit()
        await db.refresh(user)

        return {
            "module": module,
            "message": config["initial_prompt"],
            "status": "started",
        }

    @staticmethod
    async def process_input(
        db: AsyncSession, user_id: str, module: str, user_input: str, llm: LLMProvider
    ) -> Dict[str, Any]:
        """处理用户输入"""
        if module not in OnboardingGuideService.GUIDE_CONFIGS:
            raise ValueError(f"Unknown module: {module}")

        config = OnboardingGuideService.GUIDE_CONFIGS[module]

        # 获取用户和引导状态
        result = await db.execute(select(User).where(User.id == user_id))
        user = result.scalar_one_or_none()

        if not user:
            raise ValueError("User not found")

        # 使用user_metadata字段
        if not user.user_metadata or "onboarding_guides" not in user.user_metadata:
            raise ValueError("Guide not started")

        guide_state = user.user_metadata["onboarding_guides"].get(module)
        if not guide_state:
            raise ValueError("Guide not started for this module")

        # 使用LLM验证输入相关性并提取信息
        validation_result = await OnboardingGuideService._validate_and_extract(
            llm, config["validation_prompt"], user_input
        )

        if not validation_result["relevant"]:
            # 输入不相关，引导用户
            return {
                "module": module,
                "message": f"我注意到你的回答似乎与{config['name']}无关。{validation_result.get('reason', '')}\n\n让我们回到正题：{config['initial_prompt']}",
                "status": "need_more_input",
                "entries_count": len(guide_state["entries"]),
            }

        # 输入相关，保存提取的信息
        extracted = validation_result["extracted"]
        guide_state["entries"].append({
            "timestamp": datetime.utcnow().isoformat(),
            "raw_input": user_input,
            "extracted": extracted,
        })

        # 标记字段已修改
        attributes.flag_modified(user, 'user_metadata')

        # 保存到对应的数据表
        await OnboardingGuideService._save_to_database(
            db, user_id, module, extracted
        )

        await db.commit()
        await db.refresh(user)

        # 检查是否满足最小条目要求
        entries_count = len(guide_state["entries"])
        min_entries = config["min_entries"]

        if entries_count >= min_entries:
            # 满足要求，可以完成
            return {
                "module": module,
                "message": f"太好了！我已经记录了你的{config['name']}信息。你可以选择继续添加更多内容，或者进入下一步。",
                "status": "can_complete",
                "entries_count": entries_count,
            }
        else:
            # 需要更多输入
            return {
                "module": module,
                "message": f"很好！我已经记录了这条信息。你还可以继续分享更多内容，或者选择跳过进入下一步。",
                "status": "need_more_input",
                "entries_count": entries_count,
            }

    @staticmethod
    async def complete_guide(
        db: AsyncSession, user_id: str, module: str
    ) -> Dict[str, Any]:
        """完成某个模块的引导"""
        result = await db.execute(select(User).where(User.id == user_id))
        user = result.scalar_one_or_none()

        if not user:
            raise ValueError("User not found")

        # 使用user_metadata字段
        if not user.user_metadata or "onboarding_guides" not in user.user_metadata:
            raise ValueError("Guide not started")

        guide_state = user.user_metadata["onboarding_guides"].get(module)
        if not guide_state:
            raise ValueError("Guide not started for this module")

        guide_state["completed"] = True
        guide_state["completed_at"] = datetime.utcnow().isoformat()

        # 标记字段已修改
        attributes.flag_modified(user, 'user_metadata')

        await db.commit()
        await db.refresh(user)

        return {
            "module": module,
            "status": "completed",
            "entries_count": len(guide_state["entries"]),
        }

    @staticmethod
    async def get_guide_status(
        db: AsyncSession, user_id: str, module: str
    ) -> Dict[str, Any]:
        """获取引导状态"""
        result = await db.execute(select(User).where(User.id == user_id))
        user = result.scalar_one_or_none()

        if not user:
            return {"module": module, "status": "not_started"}

        # 使用user_metadata字段
        if not user.user_metadata or "onboarding_guides" not in user.user_metadata:
            return {"module": module, "status": "not_started"}

        guide_state = user.user_metadata["onboarding_guides"].get(module)
        if not guide_state:
            return {"module": module, "status": "not_started"}

        return {
            "module": module,
            "status": "completed" if guide_state["completed"] else "in_progress",
            "entries_count": len(guide_state["entries"]),
            "started_at": guide_state["started_at"],
            "completed_at": guide_state.get("completed_at"),
        }

    @staticmethod
    async def _validate_and_extract(
        llm_client, validation_prompt: str, user_input: str
    ) -> Dict[str, Any]:
        """使用LLM验证输入并提取信息"""
        try:
            messages = [
                {"role": "system", "content": validation_prompt},
                {"role": "user", "content": user_input},
            ]

            response = await llm_client.chat(messages, temperature=0.3)
            result = json.loads(response)
            return result
        except Exception as e:
            # LLM调用失败，默认认为输入相关
            print(f"LLM validation failed: {e}")
            return {
                "relevant": True,
                "extracted": {"raw_content": user_input},
            }

    @staticmethod
    async def _save_to_database(
        db: AsyncSession, user_id: str, module: str, extracted: Dict[str, Any]
    ):
        """保存提取的信息到对应的数据表"""
        if module == "memory":
            memory = Memory(
                user_id=user_id,
                memory_type="onboarding",
                content=f"{extracted.get('title', '未命名记忆')}: {extracted.get('content', '')} ({extracted.get('time_period', '')})",
                importance=3,
                source="onboarding",
            )
            db.add(memory)

        elif module == "knowledge":
            # 如果是人物类型，保存到knowledge_persons表
            if extracted.get("entity_type") == "person":
                person = KnowledgePerson(
                    user_id=user_id,
                    name=extracted.get("entity_name", ""),
                    relationship=extracted.get("description", ""),
                )
                db.add(person)
            # 其他类型暂时存储在User.metadata中

        # 其他模块的数据可以暂时存储在User.metadata中
        # 后续可以创建专门的表
