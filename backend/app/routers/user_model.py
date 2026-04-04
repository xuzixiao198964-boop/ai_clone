from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.deps import get_current_user
from app.models import User
from app.schemas import BaseResponse
from app.services.user_model import UserModelService

router = APIRouter(prefix="/api/v1/user-model", tags=["user-model"])


@router.get("/complete", response_model=BaseResponse)
async def get_complete_model(
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    """获取用户完整性格模型"""
    model = await UserModelService.generate_complete_model(db, user.id)
    return BaseResponse(data=model)


@router.post("/snapshot", response_model=BaseResponse)
async def save_snapshot(
    trigger: str,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    """保存用户模型快照"""
    snapshot = await UserModelService.save_model_snapshot(db, user.id, trigger)
    return BaseResponse(data=snapshot, message="Model snapshot saved")


@router.get("/evolution", response_model=BaseResponse)
async def get_evolution(
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    """获取用户模型演化历史"""
    evolution = await UserModelService.get_model_evolution(db, user.id)
    return BaseResponse(data=evolution)


@router.post("/update-from-interaction", response_model=BaseResponse)
async def update_from_interaction(
    interaction_data: dict,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    """根据交互数据更新模型"""
    await UserModelService.update_model_from_interaction(db, user.id, interaction_data)
    return BaseResponse(message="Model updated from interaction")
