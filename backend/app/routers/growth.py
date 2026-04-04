from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.deps import get_current_user
from app.models import User
from app.schemas import (
    BaseResponse,
    CapsuleCreate,
    CapsuleResponse,
    GrowthArchiveResponse,
    SnapshotCreate,
    SnapshotResponse,
)
from app.services.growth import GrowthService

router = APIRouter(prefix="/api/v1/growth", tags=["growth"])


@router.post("/snapshots", response_model=BaseResponse[SnapshotResponse])
async def create_snapshot(
    data: SnapshotCreate,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    snapshot = await GrowthService.create_snapshot(db, user.id, data)
    return BaseResponse(data=SnapshotResponse.model_validate(snapshot, from_attributes=True))


@router.get("/snapshots", response_model=BaseResponse[list[SnapshotResponse]])
async def list_snapshots(
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    snapshots = await GrowthService.list_snapshots(db, user.id)
    return BaseResponse(
        data=[SnapshotResponse.model_validate(s, from_attributes=True) for s in snapshots]
    )


@router.post("/capsules", response_model=BaseResponse[CapsuleResponse])
async def create_capsule(
    data: CapsuleCreate,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    capsule = await GrowthService.create_capsule(db, user.id, data)
    return BaseResponse(data=CapsuleResponse.model_validate(capsule, from_attributes=True))


@router.get("/capsules", response_model=BaseResponse[list[CapsuleResponse]])
async def list_capsules(
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    capsules = await GrowthService.list_capsules(db, user.id)
    return BaseResponse(
        data=[CapsuleResponse.model_validate(c, from_attributes=True) for c in capsules]
    )


@router.post("/capsules/{capsule_id}/unlock", response_model=BaseResponse[CapsuleResponse])
async def unlock_capsule(
    capsule_id: str,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    capsule = await GrowthService.unlock_capsule(db, user.id, capsule_id)
    return BaseResponse(data=CapsuleResponse.model_validate(capsule, from_attributes=True))


@router.get("/archive", response_model=BaseResponse[GrowthArchiveResponse])
async def get_archive(
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    archive = await GrowthService.get_archive(db, user.id)
    return BaseResponse(
        data=GrowthArchiveResponse(
            snapshots=[SnapshotResponse.model_validate(s, from_attributes=True) for s in archive["snapshots"]],
            personality_changes=archive["personality_changes"],
        )
    )
