from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.deps import get_current_user
from app.models import User
from app.schemas import (
    BaseResponse,
    EmotionAnalyzeRequest,
    EmotionRecordResponse,
    EmotionResponse,
    EmotionTrendResponse,
)
from app.services.emotion import EmotionService

router = APIRouter(prefix="/api/v1/emotions", tags=["emotions"])


@router.post("/analyze", response_model=BaseResponse[EmotionResponse])
async def analyze_emotion(
    data: EmotionAnalyzeRequest,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    analysis = EmotionService.analyze_text(data.text)
    await EmotionService.create_record(
        db,
        user_id=user.id,
        emotion_type=analysis["emotion_type"],
        intensity=analysis["intensity"],
        confidence=analysis["confidence"],
        trigger=analysis["trigger"],
    )
    return BaseResponse(data=EmotionResponse(**analysis))


@router.get("/trend", response_model=BaseResponse[EmotionTrendResponse])
async def get_emotion_trend(
    days: int = Query(7, ge=1, le=365),
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    records = await EmotionService.get_trend(db, user.id, days)
    return BaseResponse(
        data=EmotionTrendResponse(
            records=[EmotionRecordResponse.model_validate(r, from_attributes=True) for r in records],
            period=f"{days}d",
        )
    )


@router.get("/records", response_model=BaseResponse[list[EmotionRecordResponse]])
async def list_emotion_records(
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    records = await EmotionService.list_records(db, user.id)
    return BaseResponse(
        data=[EmotionRecordResponse.model_validate(r, from_attributes=True) for r in records]
    )
