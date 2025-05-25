from collections.abc import Callable
from collections.abc import Coroutine
from datetime import UTC
from datetime import datetime
from typing import Annotated
from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession
from taskiq import Context
from taskiq import TaskiqMessage
from taskiq import TaskiqResult
from taskiq import TaskiqState
from taskiq_dependencies import DependencyGraph
from taskiq_dependencies import Depends
from taskiq_pipelines import PipelineMiddleware

from app.api.dependencies.request import pg_session_scope
from app.api.utils.enums.pg_enum.task_statuses_enum import TaskStatusesEnum
from app.api.utils.enums.pg_enum.task_types_enum import TaskTypesEnum
from app.api.v1.crud.task import TaskCRUD
from app.api.v1.schemas.internal.task import TaskSchema
from app.api.v1.schemas.internal.task import UpdateTaskSchema


def inject(func: Callable) -> Callable:
    """Инжектит зависимости в функции мидлвари с помощью taskiq_depends."""
    dependency_graph = DependencyGraph(func)

    async def wrapper(*args: Any, **kwargs: Any) -> Any:
        self: TaskTrackingMiddleware = args[0]
        message: TaskiqMessage = args[1]
        kwargs.update({'self': self, 'message': message})

        if len(args) > 2:
            kwargs['result'] = args[2]

        broker_ctx = self.broker.custom_dependency_context
        broker_ctx.update(
            {
                Context: Context(message, self.broker),
                TaskiqState: self.broker.state,
            },
        )
        context = dependency_graph.async_ctx(broker_ctx)
        dependencies = {**kwargs, **await context.resolve_kwargs()}
        return await func(**dependencies)

    return wrapper


class TaskTrackingMiddleware(PipelineMiddleware):
    @inject
    async def pre_execute(
        self,
        message: TaskiqMessage,
        session: Annotated[AsyncSession, Depends(pg_session_scope)],
    ) -> 'TaskiqMessage | Coroutine[Any, Any, TaskiqMessage]':
        """Метод, который выполняется перед началом выполнения задачи."""
        task_crud = TaskCRUD(db=session)
        if message.task_name in TaskTypesEnum.keys():  # noqa
            await task_crud.create(
                obj_in=TaskSchema(
                    taskiq_id=message.task_id,
                    type_id=TaskTypesEnum[message.task_name].value,
                    status_id=TaskStatusesEnum.IN_PROGRESS.value,
                    logs=None,
                    started_at=datetime.now(tz=UTC),
                    finished_at=None,
                )
            )
            await session.commit()
        return super().pre_execute(message=message)

    @inject
    async def post_execute(
        self,
        message: TaskiqMessage,
        result: TaskiqResult[Any],
        session: Annotated[AsyncSession, Depends(pg_session_scope)],
    ) -> Coroutine[Any, Any, None] | None:
        """Метод, который выполняется после завершения выполнения задачи."""
        task_crud = TaskCRUD(db=session)
        if message.task_name in TaskTypesEnum.keys():  # noqa
            status = (
                TaskStatusesEnum.FINISHED_SUCCESS
                if not result.error
                else TaskStatusesEnum.FAILED.value
            )
            await task_crud.update_by_taskiq_id(
                taskiq_id=message.task_id,
                obj_in=UpdateTaskSchema(
                    status_id=status,
                    logs=repr(result.error) if result.error else None,
                    finished_at=datetime.now(tz=UTC),
                ),
            )
            await session.commit()

        result.is_err = False
        result.error = None

        return super().post_execute(message=message, result=result)

    async def fail_pipeline(self, last_task_id: str) -> None:
        """Переопределение метода, чтобы пайплайн не останавливался при ошибке."""
        pass
