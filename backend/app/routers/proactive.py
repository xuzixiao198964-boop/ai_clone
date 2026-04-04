from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.deps import get_current_user
from app.models import User
from app.schemas import (
    BaseResponse,
    ProactiveMessageResponse,
    ProactiveRuleResponse,
    ProactiveSettingsUpdate,
)
from app.services.proactive import ProactiveService

router = APIRouter(prefix="/api/v1/proactive", tags=["proactive"])


@router.get("/rules", response_model=BaseResponse[list[ProactiveRuleResponse]])
async def list_rules(
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    rules = await ProactiveService.list_rules(db, user.id)
    return BaseResponse(
        data=[ProactiveRuleResponse.model_validate(r, from_attributes=True) for r in rules]
    )


@router.post("/rules", response_model=BaseResponse[ProactiveRuleResponse])
async def create_rule(
    data: ProactiveSettingsUpdate,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    rule = await ProactiveService.create_rule(db, user.id, data)
    return BaseResponse(data=ProactiveRuleResponse.model_validate(rule, from_attributes=True))


@router.put("/rules/{rule_id}", response_model=BaseResponse[ProactiveRuleResponse])
async def update_rule(
    rule_id: str,
    data: ProactiveSettingsUpdate,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    rule = await ProactiveService.update_rule(db, user.id, rule_id, data)
    return BaseResponse(data=ProactiveRuleResponse.model_validate(rule, from_attributes=True))


@router.delete("/rules/{rule_id}", response_model=BaseResponse)
async def delete_rule(
    rule_id: str,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    await ProactiveService.delete_rule(db, user.id, rule_id)
    return BaseResponse(message="Rule deleted")


@router.get("/messages", response_model=BaseResponse[list[ProactiveMessageResponse]])
async def list_messages(
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    messages = await ProactiveService.list_messages(db, user.id)
    return BaseResponse(
        data=[ProactiveMessageResponse.model_validate(m, from_attributes=True) for m in messages]
    )
