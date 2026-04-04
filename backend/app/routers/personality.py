from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.deps import get_current_user
from app.models import User
from app.schemas import (
    BaseResponse,
    PersonalityProfileResponse,
    PersonalityProfileUpdate,
    PersonalitySceneCreate,
    PersonalitySceneResponse,
    PersonalitySceneUpdate,
    PersonalityTestSubmit,
)
from app.services.personality import PersonalityService

router = APIRouter(prefix="/api/v1/personality", tags=["personality"])


@router.post("/test", response_model=BaseResponse[PersonalityProfileResponse])
async def submit_test(
    data: PersonalityTestSubmit,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    profile = await PersonalityService.submit_test(db, user.id, data)
    return BaseResponse(data=PersonalityProfileResponse.model_validate(profile, from_attributes=True))


@router.get("/profile", response_model=BaseResponse[PersonalityProfileResponse])
async def get_profile(
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    profile = await PersonalityService.get_profile(db, user.id)
    return BaseResponse(data=PersonalityProfileResponse.model_validate(profile, from_attributes=True))


@router.put("/profile", response_model=BaseResponse[PersonalityProfileResponse])
async def update_profile(
    data: PersonalityProfileUpdate,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    profile = await PersonalityService.update_profile(db, user.id, data)
    return BaseResponse(data=PersonalityProfileResponse.model_validate(profile, from_attributes=True))


@router.get("/scenes", response_model=BaseResponse[list[PersonalitySceneResponse]])
async def list_scenes(
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    scenes = await PersonalityService.list_scenes(db, user.id)
    return BaseResponse(
        data=[PersonalitySceneResponse.model_validate(s, from_attributes=True) for s in scenes]
    )


@router.post("/scenes", response_model=BaseResponse[PersonalitySceneResponse])
async def create_scene(
    data: PersonalitySceneCreate,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    scene = await PersonalityService.create_scene(db, user.id, data)
    return BaseResponse(data=PersonalitySceneResponse.model_validate(scene, from_attributes=True))


@router.put("/scenes/{scene_id}", response_model=BaseResponse[PersonalitySceneResponse])
async def update_scene(
    scene_id: str,
    data: PersonalitySceneUpdate,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    scene = await PersonalityService.update_scene(db, user.id, scene_id, data)
    return BaseResponse(data=PersonalitySceneResponse.model_validate(scene, from_attributes=True))


@router.delete("/scenes/{scene_id}", response_model=BaseResponse)
async def delete_scene(
    scene_id: str,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    await PersonalityService.delete_scene(db, user.id, scene_id)
    return BaseResponse(message="Scene deleted")
