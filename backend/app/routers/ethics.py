from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.deps import get_current_user
from app.models import User
from app.schemas import (
    BaseResponse,
    HeirCreate,
    HeirResponse,
    HeirUpdate,
    WillResponse,
    WillUpdate,
)
from app.services.ethics import EthicsService

router = APIRouter(prefix="/api/v1/ethics", tags=["ethics"])


@router.get("/will", response_model=BaseResponse[WillResponse | None])
async def get_will(
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    will = await EthicsService.get_will(db, user.id)
    data = WillResponse.model_validate(will, from_attributes=True) if will else None
    return BaseResponse(data=data)


@router.put("/will", response_model=BaseResponse[WillResponse])
async def update_will(
    data: WillUpdate,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    will = await EthicsService.create_or_update_will(db, user.id, data)
    return BaseResponse(data=WillResponse.model_validate(will, from_attributes=True))


@router.get("/heirs", response_model=BaseResponse[list[HeirResponse]])
async def list_heirs(
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    heirs = await EthicsService.list_heirs(db, user.id)
    return BaseResponse(
        data=[HeirResponse.model_validate(h, from_attributes=True) for h in heirs]
    )


@router.post("/heirs", response_model=BaseResponse[HeirResponse])
async def add_heir(
    data: HeirCreate,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    heir = await EthicsService.add_heir(db, user.id, data)
    return BaseResponse(data=HeirResponse.model_validate(heir, from_attributes=True))


@router.put("/heirs/{heir_id}", response_model=BaseResponse[HeirResponse])
async def update_heir(
    heir_id: str,
    data: HeirUpdate,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    heir = await EthicsService.update_heir(db, user.id, heir_id, data)
    return BaseResponse(data=HeirResponse.model_validate(heir, from_attributes=True))


@router.delete("/heirs/{heir_id}", response_model=BaseResponse)
async def remove_heir(
    heir_id: str,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    await EthicsService.remove_heir(db, user.id, heir_id)
    return BaseResponse(message="Heir removed")
