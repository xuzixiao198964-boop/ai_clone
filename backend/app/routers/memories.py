from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.deps import get_current_user
from app.models import User
from app.schemas import (
    BaseResponse,
    MemoryCreate,
    MemoryResponse,
    MemorySearch,
    MemoryUpdate,
)
from app.services.memory import MemoryService

router = APIRouter(prefix="/api/v1/memories", tags=["memories"])


@router.post("/", response_model=BaseResponse[MemoryResponse])
async def create_memory(
    data: MemoryCreate,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    memory = await MemoryService.create(db, user.id, data)
    return BaseResponse(data=MemoryResponse.model_validate(memory, from_attributes=True))


@router.get("/", response_model=BaseResponse[list[MemoryResponse]])
async def list_memories(
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    memories = await MemoryService.list_all(db, user.id)
    return BaseResponse(
        data=[MemoryResponse.model_validate(m, from_attributes=True) for m in memories]
    )


@router.get("/{memory_id}", response_model=BaseResponse[MemoryResponse])
async def get_memory(
    memory_id: str,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    memory = await MemoryService.get_by_id(db, user.id, memory_id)
    return BaseResponse(data=MemoryResponse.model_validate(memory, from_attributes=True))


@router.put("/{memory_id}", response_model=BaseResponse[MemoryResponse])
async def update_memory(
    memory_id: str,
    data: MemoryUpdate,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    memory = await MemoryService.update(db, user.id, memory_id, data)
    return BaseResponse(data=MemoryResponse.model_validate(memory, from_attributes=True))


@router.delete("/{memory_id}", response_model=BaseResponse)
async def delete_memory(
    memory_id: str,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    await MemoryService.delete(db, user.id, memory_id)
    return BaseResponse(message="Memory deleted")


@router.post("/search", response_model=BaseResponse[list[MemoryResponse]])
async def search_memories(
    data: MemorySearch,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    results = await MemoryService.search(db, user.id, data)
    return BaseResponse(
        data=[MemoryResponse.model_validate(m, from_attributes=True) for m in results]
    )
