from collections.abc import AsyncGenerator
from contextlib import AsyncExitStack
from contextlib import asynccontextmanager

import boto3.session

from aiobotocore.session import AioSession
from sqlalchemy.ext.asyncio import create_async_engine

from app.api.dependencies.dependency_keys import DependencyKey
from app.api.dependencies.dependency_keys import LazyDependencyKey
from app.api.v1.services.pagination import PaginationService
from app.config import config


@asynccontextmanager
async def setup_dependencies() -> AsyncGenerator[dict, None]:
    """Устанавливает все зависимости уровня APP."""
    async with AsyncExitStack() as stack:
        engine = create_async_engine(
            config.postgres.database_uri,
            pool_size=config.postgres.pool_size,
            max_overflow=config.postgres.overflow_pool_size,
            pool_pre_ping=True,
            # echo=True,
        )
        dependencies = [
            PaginationService(),
            DependencyKey(
                dependency_key='s3_client',
                instance=await stack.enter_async_context(
                    AioSession().create_client(
                        service_name='s3',
                        endpoint_url=config.s3.url,
                        aws_access_key_id=config.s3.access_key_id,
                        aws_secret_access_key=config.s3.secret_access_key,
                        region_name=config.s3.region_name,
                        use_ssl=config.s3.secure,
                        verify=config.s3.verify,
                        config=boto3.session.Config(
                            signature_version=config.s3.signature_version
                        ),
                    ),
                ),
            ),
            engine,
        ]

        dependencies_result = {}
        for dependency in dependencies:
            match dependency:
                case LazyDependencyKey() | DependencyKey() as key:
                    dependencies_result[key.key] = key
                case dependency:
                    key = DependencyKey(tp=type(dependency), instance=dependency)
                    dependencies_result[key.key] = key
        yield dependencies_result
        await engine.dispose()
        await stack.aclose()
