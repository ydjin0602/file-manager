from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies.request import pg_session_scope
from app.api.v1.usecases.enum.get import GetEnumsUsecase
from app.api.v1.usecases.tasks.delete_tasks import DeleteTasksUsecase


async def get_enums_scope() -> GetEnumsUsecase:
    """DI Scope для GetEnumsUsecase."""
    return GetEnumsUsecase()


async def delete_tasks_scope(
    session: AsyncSession = Depends(pg_session_scope),
) -> DeleteTasksUsecase:
    """DI Scope для DeleteTasksUsecase."""
    return DeleteTasksUsecase(session=session)
