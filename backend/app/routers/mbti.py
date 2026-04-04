from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.deps import get_current_user
from app.models import User
from app.schemas import BaseResponse
from app.services.mbti import MBTIService

router = APIRouter(prefix="/api/v1/mbti", tags=["mbti"])


class AnswerRequest(BaseModel):
    question_id: str
    answer: str


@router.post("/start", response_model=BaseResponse)
async def start_test(
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    """开始MBTI测试，返回第一个问题"""
    question = await MBTIService.start_test(db, user.id)
    return BaseResponse(data=question)


@router.post("/answer", response_model=BaseResponse)
async def submit_answer(
    request: AnswerRequest,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    """提交答案，返回下一个问题或测试结果"""
    result = await MBTIService.submit_answer(db, user.id, request.question_id, request.answer)
    return BaseResponse(data=result)


@router.get("/progress", response_model=BaseResponse)
async def get_progress(
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    """获取当前测试进度"""
    progress = await MBTIService.get_progress(db, user.id)
    return BaseResponse(data=progress)


@router.post("/reset", response_model=BaseResponse)
async def reset_test(
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    """重置测试"""
    await MBTIService.reset_test(db, user.id)
    return BaseResponse(message="Test reset successfully")
