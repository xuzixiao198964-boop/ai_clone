from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.llm import LLMProvider
from app.models import Conversation, Message, PersonalityProfile
from app.schemas import AppException, ConversationCreate, MessageCreate


class ChatService:
    @staticmethod
    async def create_conversation(
        db: AsyncSession, user_id: str, data: ConversationCreate
    ) -> Conversation:
        conv = Conversation(
            user_id=user_id,
            title=data.title or "New Chat",
            scene=data.scene or "daily",
        )
        db.add(conv)
        await db.commit()
        await db.refresh(conv)
        return conv

    @staticmethod
    async def list_conversations(db: AsyncSession, user_id: str) -> list[Conversation]:
        result = await db.execute(
            select(Conversation)
            .where(Conversation.user_id == user_id)
            .order_by(Conversation.updated_at.desc())
        )
        return list(result.scalars().all())

    @staticmethod
    async def _get_conversation(db: AsyncSession, user_id: str, conv_id: str) -> Conversation:
        result = await db.execute(
            select(Conversation).where(
                Conversation.id == conv_id, Conversation.user_id == user_id
            )
        )
        conv = result.scalar_one_or_none()
        if not conv:
            raise AppException(code=40403, message="Conversation not found", status_code=404)
        return conv

    @staticmethod
    async def _build_system_prompt(db: AsyncSession, user_id: str) -> str:
        result = await db.execute(
            select(PersonalityProfile).where(PersonalityProfile.user_id == user_id)
        )
        profile = result.scalar_one_or_none()

        base_prompt = "You are an AI clone. Respond naturally and helpfully."
        if profile and profile.dimensions:
            traits = ", ".join(
                f"{k}: {v:.1f}" for k, v in profile.dimensions.items()
            )
            base_prompt += f"\n\nPersonality traits: {traits}"
            if profile.core_tags:
                base_prompt += f"\nCore tags: {profile.core_tags}"
            if profile.taboos:
                base_prompt += f"\nAvoid topics: {profile.taboos}"

        return base_prompt

    @staticmethod
    async def send_message(
        db: AsyncSession,
        user_id: str,
        conv_id: str,
        data: MessageCreate,
        llm: LLMProvider,
    ) -> Message:
        conv = await ChatService._get_conversation(db, user_id, conv_id)

        user_msg = Message(
            conversation_id=conv.id,
            role="user",
            content=data.content,
        )
        db.add(user_msg)
        await db.flush()

        system_prompt = await ChatService._build_system_prompt(db, user_id)

        recent_result = await db.execute(
            select(Message)
            .where(Message.conversation_id == conv_id)
            .order_by(Message.created_at.desc())
            .limit(20)
        )
        recent_msgs = list(reversed(recent_result.scalars().all()))

        messages = [{"role": "system", "content": system_prompt}]
        for msg in recent_msgs:
            messages.append({"role": msg.role, "content": msg.content})

        ai_response = await llm.generate(messages)

        assistant_msg = Message(
            conversation_id=conv.id,
            role="assistant",
            content=ai_response,
        )
        db.add(assistant_msg)
        await db.commit()
        await db.refresh(assistant_msg)
        return assistant_msg

    @staticmethod
    async def get_messages(
        db: AsyncSession,
        user_id: str,
        conv_id: str,
        limit: int = 50,
        offset: int = 0,
    ) -> list[Message]:
        await ChatService._get_conversation(db, user_id, conv_id)
        result = await db.execute(
            select(Message)
            .where(Message.conversation_id == conv_id)
            .order_by(Message.created_at.asc())
            .offset(offset)
            .limit(limit)
        )
        return list(result.scalars().all())
