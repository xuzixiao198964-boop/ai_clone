"""
引导流程对话式API路由
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel
from typing import Optional

from app.database import get_db
from app.deps import get_current_user, get_llm
from app.models import User
from app.llm import LLMProvider
from app.services.onboarding_guide import OnboardingGuideService


router = APIRouter(prefix="/api/v1/onboarding-guide", tags=["onboarding-guide"])


class StartGuideRequest(BaseModel):
    module: str  # memory, knowledge, emotions, growth, ethics


class ProcessInputRequest(BaseModel):
    module: str
    user_input: str


class CompleteGuideRequest(BaseModel):
    module: str


@router.post("/start")
async def start_guide(
    request: StartGuideRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """开始某个模块的引导"""
    try:
        result = await OnboardingGuideService.start_guide(
            db, current_user.id, request.module
        )
        return result
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/process")
async def process_input(
    request: ProcessInputRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    llm: LLMProvider = Depends(get_llm),
):
    """处理用户输入"""
    try:
        result = await OnboardingGuideService.process_input(
            db, current_user.id, request.module, request.user_input, llm
        )
        return result
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/complete")
async def complete_guide(
    request: CompleteGuideRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """完成某个模块的引导"""
    try:
        result = await OnboardingGuideService.complete_guide(
            db, current_user.id, request.module
        )
        return result
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/status/{module}")
async def get_guide_status(
    module: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """获取引导状态"""
    try:
        result = await OnboardingGuideService.get_guide_status(
            db, current_user.id, module
        )
        return result
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/jump-to-step")
async def jump_to_step(
    step_index: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """跳转到指定步骤（保存当前进度）"""
    # 这个接口主要用于前端状态管理
    # 实际的数据已经在process_input中保存
    return {"status": "ok", "step_index": step_index}
