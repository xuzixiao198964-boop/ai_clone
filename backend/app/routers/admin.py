from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.deps import get_current_admin
from app.models import User
from app.schemas import (
    AdminUserResponse,
    AdminUserStatusUpdate,
    ApiKeyCreate,
    ApiKeyCreateResponse,
    ApiKeyResponse,
    AuditLogResponse,
    BaseResponse,
    SystemConfigBatchUpdate,
    SystemConfigResponse,
)
from app.services.admin import AdminService
from app.services.config import ConfigService

router = APIRouter(prefix="/api/v1/admin", tags=["admin"])


@router.get("/users", response_model=BaseResponse[list[AdminUserResponse]])
async def list_users(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(get_current_admin),
):
    users = await AdminService.list_users(db, skip, limit)
    return BaseResponse(
        data=[AdminUserResponse.model_validate(u, from_attributes=True) for u in users]
    )


@router.get("/users/{user_id}", response_model=BaseResponse[AdminUserResponse])
async def get_user_detail(
    user_id: str,
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(get_current_admin),
):
    user = await AdminService.get_user_detail(db, user_id)
    return BaseResponse(data=AdminUserResponse.model_validate(user, from_attributes=True))


@router.put("/users/{user_id}/status", response_model=BaseResponse[AdminUserResponse])
async def toggle_user_status(
    user_id: str,
    data: AdminUserStatusUpdate,
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(get_current_admin),
):
    user = await AdminService.toggle_user_status(db, user_id, data.status)
    await AdminService.create_audit_log(
        db,
        user_id=admin.id,
        action="toggle_user_status",
        resource_type="user",
        resource_id=user_id,
        detail={"new_status": data.status},
    )
    return BaseResponse(data=AdminUserResponse.model_validate(user, from_attributes=True))


@router.get("/api-keys", response_model=BaseResponse[list[ApiKeyResponse]])
async def list_api_keys(
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(get_current_admin),
):
    keys = await AdminService.list_api_keys(db)
    return BaseResponse(
        data=[ApiKeyResponse.model_validate(k, from_attributes=True) for k in keys]
    )


@router.post("/api-keys", response_model=BaseResponse[ApiKeyCreateResponse])
async def create_api_key(
    data: ApiKeyCreate,
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(get_current_admin),
):
    key, raw_key = await AdminService.create_api_key(db, admin.id, data)
    return BaseResponse(
        data=ApiKeyCreateResponse(
            id=key.id,
            name=key.name,
            raw_key=raw_key,
            is_active=key.is_active,
            permissions=key.permissions,
            created_at=key.created_at,
            expires_at=key.expires_at,
        )
    )


@router.delete("/api-keys/{key_id}", response_model=BaseResponse)
async def revoke_api_key(
    key_id: str,
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(get_current_admin),
):
    await AdminService.revoke_api_key(db, key_id)
    return BaseResponse(message="API key revoked")


@router.get("/audit-logs", response_model=BaseResponse[list[AuditLogResponse]])
async def list_audit_logs(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(get_current_admin),
):
    logs = await AdminService.list_audit_logs(db, skip, limit)
    return BaseResponse(
        data=[AuditLogResponse.model_validate(lg, from_attributes=True) for lg in logs]
    )


@router.get("/settings", response_model=BaseResponse[list[SystemConfigResponse]])
async def list_settings(
    category: str | None = Query(None),
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(get_current_admin),
):
    configs = await ConfigService.get_all(db, category)
    data = []
    for c in configs:
        resp = SystemConfigResponse.model_validate(c, from_attributes=True)
        if c.is_secret and c.value:
            resp.value = "••••••" + c.value[-4:] if len(c.value) > 4 else "••••••"
        data.append(resp)
    return BaseResponse(data=data)


@router.put("/settings", response_model=BaseResponse[list[SystemConfigResponse]])
async def update_settings(
    data: SystemConfigBatchUpdate,
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(get_current_admin),
):
    updated = await ConfigService.batch_update(
        db,
        [item.model_dump() for item in data.items],
        updated_by=admin.id,
    )
    await AdminService.create_audit_log(
        db,
        user_id=admin.id,
        action="update_system_settings",
        resource_type="system_config",
        detail={"keys": [item.key for item in data.items]},
    )
    result = []
    for c in updated:
        resp = SystemConfigResponse.model_validate(c, from_attributes=True)
        if c.is_secret and c.value:
            resp.value = "••••••" + c.value[-4:] if len(c.value) > 4 else "••••••"
        result.append(resp)
    return BaseResponse(data=result)
