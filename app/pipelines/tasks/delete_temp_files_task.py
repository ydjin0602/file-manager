from loguru import logger
from taskiq import TaskiqDepends

from app.api.dependencies.usecase import delete_temp_files_scope
from app.api.utils.enums.pg_enum.task_types_enum import TaskTypesEnum
from app.api.v1.usecases.file.delete_temp import DeleteTempFilesUsecase
from app.pipelines.broker import broker


@broker.task(task_name=TaskTypesEnum.DELETE_TEMP_FILES.name)
async def delete_temp_files_task(
    usecase: DeleteTempFilesUsecase = TaskiqDepends(delete_temp_files_scope),
) -> None:
    """Таска для очистки временных файлов."""
    logger.info('Запускаю задачу очистки временных файлов')
    deleted_count = await usecase()
    logger.success(f'Удалил {deleted_count} временных файлов!')
    logger.info('Задача очистки временных файлов завершена!')
