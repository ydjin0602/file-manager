from loguru import logger
from taskiq import TaskiqDepends

from app.api.dependencies.usecase import delete_tasks_scope
from app.api.utils.enums.pg_enum.task_types_enum import TaskTypesEnum
from app.api.v1.usecases.tasks.delete_tasks import DeleteTasksUsecase
from app.pipelines.broker import broker


@broker.task(task_name=TaskTypesEnum.DELETE_TASKS.name)
async def delete_tasks_task(
    usecase: DeleteTasksUsecase = TaskiqDepends(delete_tasks_scope),
) -> None:
    """Таска для очистки устаревших задач."""
    logger.info('Запускаю задачу очистки устаревших задач')
    deleted_count = await usecase()
    logger.success(f'Удалил {deleted_count} задач!')
    logger.info('Задача очистки устаревших задач завершена!')
