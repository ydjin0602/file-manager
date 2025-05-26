from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies.request import pg_session_scope
from app.api.dependencies.request import s3_client_scope
from app.api.v1.usecases.enum.get import GetEnumsUsecase
from app.api.v1.usecases.file.accept import AcceptFileUsecase
from app.api.v1.usecases.file.delete_temp import DeleteTempFilesUsecase
from app.api.v1.usecases.file.generate_upload_url import GenerateUploadUrlUsecase
from app.api.v1.usecases.tasks.delete_tasks import DeleteTasksUsecase
from app.infra.s3.client import S3Client


async def get_enums_scope() -> GetEnumsUsecase:
    """DI Scope для GetEnumsUsecase."""
    return GetEnumsUsecase()


async def delete_tasks_scope(
    session: AsyncSession = Depends(pg_session_scope),
) -> DeleteTasksUsecase:
    """DI Scope для DeleteTasksUsecase."""
    return DeleteTasksUsecase(session=session)


async def delete_temp_files_scope(
    session: AsyncSession = Depends(pg_session_scope),
    s3_client: S3Client = Depends(s3_client_scope),
) -> DeleteTempFilesUsecase:
    """DI Scope для DeleteTempFilesUsecase."""
    return DeleteTempFilesUsecase(
        session=session,
        s3_client=s3_client,
    )


async def generate_upload_url_scope(
    session: AsyncSession = Depends(pg_session_scope),
    s3_client: S3Client = Depends(s3_client_scope),
) -> GenerateUploadUrlUsecase:
    """DI Scope для UploadFileUsecase."""
    return GenerateUploadUrlUsecase(
        session=session,
        s3_client=s3_client,
    )


async def accept_file_scope(
    session: AsyncSession = Depends(pg_session_scope),
    s3_client: S3Client = Depends(s3_client_scope),
) -> AcceptFileUsecase:
    """DI Scope для AcceptFileUsecase."""
    return AcceptFileUsecase(
        session=session,
        s3_client=s3_client,
    )
