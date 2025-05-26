from aiobotocore.client import AioBaseClient
from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncEngine
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.ext.asyncio import async_sessionmaker

from app.api.dependencies.dependency_keys import dependency_getter
from app.api.v1.services.pagination import PaginationService

pagination_service_scope = dependency_getter(tp=PaginationService)
s3_aio_base_client_scope = dependency_getter(
    tp=AioBaseClient,
    dependency_key='s3_client',
)
pg_engine_scope = dependency_getter(tp=AsyncEngine)


async def pg_sessionmaker_scope(
    pg_engine: AsyncEngine = Depends(pg_engine_scope),
) -> async_sessionmaker[AsyncSession]:
    """DI Scope для pg_sessionmaker."""
    sessionmaker = async_sessionmaker(bind=pg_engine, expire_on_commit=False)
    return sessionmaker
