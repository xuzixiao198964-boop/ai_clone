from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.deps import get_current_user, get_llm
from app.llm import LLMProvider
from app.models import User
from app.schemas import (
    BaseResponse,
    ConversationCreate,
    ConversationResponse,
    MessageCreate,
    MessageResponse,
)
from app.services.chat import ChatService

router = APIRouter(prefix="/api/v1/conversations", tags=["conversations"])


@router.post("/", response_model=BaseResponse[ConversationResponse])
async def create_conversation(
    data: ConversationCreate,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    conv = await ChatService.create_conversation(db, user.id, data)
    return BaseResponse(data=ConversationResponse.model_validate(conv, from_attributes=True))


@router.get("/", response_model=BaseResponse[list[ConversationResponse]])
async def list_conversations(
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    convs = await ChatService.list_conversations(db, user.id)
    return BaseResponse(
        data=[ConversationResponse.model_validate(c, from_attributes=True) for c in convs]
    )


@router.post("/{conv_id}/messages", response_model=BaseResponse[MessageResponse])
async def send_message(
    conv_id: str,
    data: MessageCreate,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
    llm: LLMProvider = Depends(get_llm),
):
    msg = await ChatService.send_message(db, user.id, conv_id, data, llm)
    return BaseResponse(data=MessageResponse.model_validate(msg, from_attributes=True))


@router.get("/{conv_id}/messages", response_model=BaseResponse[list[MessageResponse]])
async def get_messages(
    conv_id: str,
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    msgs = await ChatService.get_messages(db, user.id, conv_id, limit, offset)
    return BaseResponse(
        data=[MessageResponse.model_validate(m, from_attributes=True) for m in msgs]
    )
