from loguru import logger
from taskiq_pipelines import Pipeline

from app.config import config
from app.pipelines.broker import broker
from app.pipelines.tasks.delete_tasks_task import delete_tasks_task
from app.pipelines.tasks.delete_temp_files_task import delete_temp_files_task


@broker.task(
    task_name='delete_pipeline',
    schedule=[
        {
            'cron': config.cron.delete_pipeline_cron,
        },
    ],
)
async def delete_pipeline() -> None:
    """Пайплайн для очистки базы от удаленных объектов."""
    logger.info('Запускаю флоу очистки пг от неактуальных данных!')
    pipe = Pipeline(
        broker,
        delete_tasks_task,
    ).call_after(
        delete_temp_files_task,
    )

    await pipe.kiq()
