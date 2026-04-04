from datetime import datetime

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import DataImport


class DataService:
    @staticmethod
    async def create_import_record(
        db: AsyncSession,
        user_id: str,
        file_name: str,
        file_type: str,
        file_size: int,
    ) -> DataImport:
        record = DataImport(
            user_id=user_id,
            file_name=file_name,
            file_type=file_type,
            file_size=file_size,
        )
        db.add(record)
        await db.commit()
        await db.refresh(record)
        return record

    @staticmethod
    async def list_imports(db: AsyncSession, user_id: str) -> list[DataImport]:
        result = await db.execute(
            select(DataImport)
            .where(DataImport.user_id == user_id)
            .order_by(DataImport.created_at.desc())
        )
        return list(result.scalars().all())

    @staticmethod
    async def update_import_status(
        db: AsyncSession,
        import_id: str,
        status: str,
        result_data: dict | None = None,
        error_message: str | None = None,
    ) -> DataImport:
        stmt_result = await db.execute(
            select(DataImport).where(DataImport.id == import_id)
        )
        record = stmt_result.scalar_one_or_none()
        if not record:
            from app.schemas import AppException
            raise AppException(code=40401, message="Import record not found", status_code=404)

        record.status = status
        if result_data is not None:
            record.result = result_data
        if error_message is not None:
            record.error_message = error_message
        if status in ("completed", "failed"):
            record.completed_at = datetime.utcnow()

        await db.commit()
        await db.refresh(record)
        return record
