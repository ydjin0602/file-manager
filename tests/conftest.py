import asyncio
import os
import platform

from collections.abc import AsyncGenerator
from collections.abc import Generator

import pytest

from alembic.config import Config
from asgi_lifespan import LifespanManager
from fastapi import FastAPI
from httpx import ASGITransport
from httpx import AsyncClient
from loguru import logger
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncEngine
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.ext.asyncio import create_async_engine
from testcontainers.postgres import PostgresContainer

from app.api.dependencies.application import pg_engine_scope
from app.api.utils.enums.env_enum import EnvEnum
from app.api.utils.sqlalchemy.base_db_model import BaseDBModel
from app.api.v1.services.pagination import PaginationService
from app.main import get_fastapi_app
from tests.consts import BASE_URL

# Нужно явно указать для тестирования миграций
os.environ['ENVIRONMENT'] = EnvEnum.PYTEST.value


@pytest.fixture(scope='session')
def pg_container_url() -> Generator[str, None, None]:
    """Инициализация тестового контейнера"""
    with PostgresContainer(image='postgres:16-alpine') as postgres:
        logger.info(postgres.get_connection_url(driver='asyncpg'))
        yield postgres.get_connection_url(driver='asyncpg')


# @pytest.fixture(scope='session')
# async def redis() -> AsyncGenerator[Redis, None]:
#     with RedisContainer(image='redis') as keydb:
#         redis = Redis.from_url(
#             f'redis://{keydb.get_container_host_ip()}:{keydb.get_exposed_port(6379)}'
#         )
#         yield redis
#         await redis.aclose()


# @pytest.fixture(scope='session')
# async def minio_client() -> AsyncGenerator[MinioConfig, None]:
#     with MinioContainer() as minio:
#         config = minio.get_config()
#         logger.info(config.get('endpoint'))
#         yield MinioConfig(
#             s3_settings=S3Settings(
#                 host=minio.get_container_host_ip(),
#                 port=minio.get_exposed_port(minio.port),
#                 access_key_id=config['access_key'],
#                 secret_access_key=config['secret_key'],
#                 verify=False,
#                 secure=False,
#                 signature_version='s3v4',
#             ),
#             minio=minio.get_client(),


@pytest.fixture(scope='session')
def alembic_config(pg_container_url: str):
    """Alembic configuration object, bound to temporary database."""
    alembic_cfg = Config('alembic.ini')
    alembic_cfg.set_main_option('sqlalchemy.url', pg_container_url)
    return alembic_cfg


@pytest.fixture(scope='session')
def alembic_engine(pg_container_url: str) -> AsyncEngine:
    return create_async_engine(pg_container_url)


@pytest.fixture(scope='session')
async def pg_engine(
    pg_container_url: str,
) -> AsyncGenerator[AsyncEngine, None]:
    engine = create_async_engine(pg_container_url)

    yield engine

    await engine.dispose()


@pytest.fixture(scope='function')
async def pg_session(
    pg_engine: AsyncEngine,
) -> AsyncGenerator[AsyncSession, None]:
    async with AsyncSession(bind=pg_engine, expire_on_commit=False) as session:
        yield session


@pytest.fixture(scope='session')
def event_loop():
    """Фикстура для получения евент лупа.
    Проверяем, закрыт ли луп, и запущен ли он на винде.
    """
    if platform.system() == 'Windows':
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
    try:
        loop = asyncio.get_running_loop()
    except RuntimeError:
        loop = asyncio.new_event_loop()
    yield loop
    loop.close()


@pytest.fixture(scope='session', autouse=False)
async def db_init(pg_engine: AsyncEngine):
    """Фикстура для скидывания состояния БД.

    Args:
        pg_engine: AsyncEngine
    """
    meta = BaseDBModel.metadata

    async with pg_engine.connect() as conn:
        await conn.execute(text('CREATE SCHEMA IF NOT EXISTS ruds;'))

        await conn.run_sync(meta.create_all)

        # for enum, model in []:  # TODO: Перечислить тут все енумы и модели
        #     await conn.execute(
        #         statement=insert(model),
        #         parameters=[{'value': e} for e in enum.keys()],  # type: ignore
        #     )

        await conn.commit()


@pytest.fixture(scope='function')
async def clear_db(pg_engine: AsyncEngine, db_init):
    """Фикстура для транкейта состояния БД."""
    yield
    meta = BaseDBModel.metadata
    async with pg_engine.connect() as conn:
        for table in reversed(meta.sorted_tables):
            # TODO: Перечислить тут все модели которые не хотим чистить
            if table.name not in ():
                await conn.execute(
                    text(
                        f'truncate table {table.schema}.{table.name} '
                        f'restart identity cascade;'
                    )
                )

        await conn.commit()


@pytest.fixture(scope='session')
def pagination_service() -> PaginationService:
    return PaginationService()


@pytest.fixture(scope='function')
async def fastapi_client(
    pg_engine: AsyncEngine,
) -> FastAPI:
    """Yields:
    c (TestClient): Экземпляр аутентифицированного клиента.
    """
    app = get_fastapi_app(logging_middleware=False)
    app.dependency_overrides[pg_engine_scope] = lambda: pg_engine
    yield app


# @pytest.fixture(scope='function')
# async def unauthenticated_client(fastapi_client: FastAPI):
#     async with (
#         LifespanManager(fastapi_client) as manager,
#         AsyncClient(
#             transport=ASGITransport(app=manager.app),
#             base_url=BASE_URL,
#             follow_redirects=True,
#         ) as client,
#     ):
#         yield client


@pytest.fixture(scope='function')
async def authenticated_client(fastapi_client):
    async with (
        LifespanManager(fastapi_client) as manager,
        AsyncClient(
            transport=ASGITransport(app=manager.app),
            base_url=BASE_URL,
            follow_redirects=True,
        ) as client,
    ):
        yield client
