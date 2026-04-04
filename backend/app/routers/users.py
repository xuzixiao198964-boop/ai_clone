from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.deps import get_current_user
from app.models import User
from app.schemas import BaseResponse, ChangePasswordRequest, UserResponse, UserUpdateRequest
from app.services.user import UserService

router = APIRouter(prefix="/api/v1/users", tags=["users"])


@router.get("/me", response_model=BaseResponse[UserResponse])
async def get_me(
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    profile = await UserService.get_profile(db, user)
    return BaseResponse(data=UserResponse.model_validate(profile, from_attributes=True))


@router.put("/me", response_model=BaseResponse[UserResponse])
async def update_me(
    data: UserUpdateRequest,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    updated = await UserService.update_profile(db, user, data)
    return BaseResponse(data=UserResponse.model_validate(updated, from_attributes=True))


@router.put("/me/password", response_model=BaseResponse)
async def change_password(
    data: ChangePasswordRequest,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    await UserService.change_password(db, user, data)
    return BaseResponse(message="Password changed successfully")


@router.get("/me/onboarding", response_model=BaseResponse)
async def get_onboarding_status(
    user: User = Depends(get_current_user),
):
    return BaseResponse(data={"onboarding_completed": user.onboarding_completed})


@router.put("/me/onboarding", response_model=BaseResponse)
async def complete_onboarding(
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    await UserService.complete_onboarding(db, user)
    return BaseResponse(message="Onboarding completed")


@router.delete("/me", response_model=BaseResponse)
async def deactivate_me(
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    await UserService.deactivate(db, user)
    return BaseResponse(message="Account deactivated")
