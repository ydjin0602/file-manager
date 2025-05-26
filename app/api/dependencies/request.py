from collections.abc import AsyncGenerator

from aiobotocore.client import AioBaseClient
from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.ext.asyncio import async_sessionmaker

from app.api.dependencies.application import pg_sessionmaker_scope
from app.api.dependencies.application import s3_aio_base_client_scope
from app.config import config
from app.infra.s3.client import S3Client


async def pg_session_scope(
    pg_sessionmaker: async_sessionmaker[AsyncSession] = Depends(pg_sessionmaker_scope),
) -> AsyncGenerator[AsyncSession, None]:
    """DI Scope для AsyncSession."""
    async with pg_sessionmaker.begin() as session:
        yield session


async def s3_client_scope(
    s3_client: AioBaseClient = Depends(s3_aio_base_client_scope),
) -> S3Client:
    """DI Scope для S3Client."""
    return S3Client(
        bucket_name=config.s3.bucket_name,
        base_url=config.s3.url,
        client=s3_client,
        max_file_size=config.s3.max_file_size,
        url_ttl=config.s3.url_ttl,
        chunk_size=config.s3.chunk_size,
    )
