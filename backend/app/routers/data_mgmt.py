from fastapi import APIRouter, Depends, UploadFile
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.deps import get_current_user
from app.models import User
from app.schemas import BaseResponse, DataImportResponse
from app.services.data import DataService

router = APIRouter(prefix="/api/v1/data", tags=["data"])


@router.post("/upload", response_model=BaseResponse[DataImportResponse])
async def upload_file(
    file: UploadFile,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    content = await file.read()
    file_size = len(content)
    file_type = file.content_type or "application/octet-stream"

    record = await DataService.create_import_record(
        db,
        user_id=user.id,
        file_name=file.filename or "unknown",
        file_type=file_type,
        file_size=file_size,
    )
    return BaseResponse(data=DataImportResponse.model_validate(record, from_attributes=True))


@router.get("/imports", response_model=BaseResponse[list[DataImportResponse]])
async def list_imports(
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    imports = await DataService.list_imports(db, user.id)
    return BaseResponse(
        data=[DataImportResponse.model_validate(i, from_attributes=True) for i in imports]
    )
