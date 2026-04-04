from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.schemas import (
    BaseResponse,
    LoginRequest,
    RefreshRequest,
    RegisterRequest,
    TokenResponse,
    UserResponse,
)
from app.services.auth import AuthService

router = APIRouter(prefix="/api/v1/auth", tags=["auth"])


@router.post("/register", response_model=BaseResponse[UserResponse])
async def register(data: RegisterRequest, db: AsyncSession = Depends(get_db)):
    user = await AuthService.register(db, data)
    return BaseResponse(data=UserResponse.model_validate(user, from_attributes=True))


@router.post("/login", response_model=BaseResponse[TokenResponse])
async def login(data: LoginRequest, db: AsyncSession = Depends(get_db)):
    user, access, refresh = await AuthService.login(db, data)
    return BaseResponse(data=TokenResponse(access_token=access, refresh_token=refresh))


@router.post("/refresh", response_model=BaseResponse[TokenResponse])
async def refresh(data: RefreshRequest, db: AsyncSession = Depends(get_db)):
    access, refresh_tok = await AuthService.refresh_token(db, data.refresh_token)
    return BaseResponse(data=TokenResponse(access_token=access, refresh_token=refresh_tok))
