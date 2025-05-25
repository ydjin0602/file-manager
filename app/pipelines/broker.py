from taskiq import InMemoryBroker
from taskiq import TaskiqEvents
from taskiq import TaskiqScheduler
from taskiq import TaskiqState
from taskiq.schedule_sources import LabelScheduleSource
from taskiq_aio_pika import AioPikaBroker

from app.api.dependencies.setup import setup_dependencies
from app.api.utils.enums.env_enum import EnvEnum
from app.api.utils.middlewares.tasks_middleware import TaskTrackingMiddleware
from app.config import config

if config.common.environment == EnvEnum.PYTEST:
    broker = InMemoryBroker()

else:
    broker = AioPikaBroker(url=config.rabbitmq.url, queue_name=config.rabbitmq.ws_queue)
broker.add_middlewares(TaskTrackingMiddleware())

scheduler = TaskiqScheduler(
    broker=broker,
    sources=[LabelScheduleSource(broker=broker)],
)


@broker.on_event(TaskiqEvents.WORKER_STARTUP)
async def worker_startup(state: TaskiqState) -> None:
    """Устанавливаем зависимости для тазика."""
    dependencies = setup_dependencies()
    for key, dep in (await dependencies.__aenter__()).items():
        setattr(state, key, dep)

    state.internal_dependencies = dependencies


@broker.on_event(TaskiqEvents.WORKER_SHUTDOWN)
async def worker_shutdown(state: TaskiqState) -> None:
    """Освобождаем все ресурсы."""
    dependencies = state.internal_dependencies
    await dependencies.__aexit__(None, None, None)
