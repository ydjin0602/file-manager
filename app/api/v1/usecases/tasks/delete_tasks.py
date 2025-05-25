from sqlalchemy.ext.asyncio import AsyncSession

from app.api.utils.usecase import Usecase
from app.api.v1.crud.task import TaskCRUD


class DeleteTasksUsecase(Usecase[None, int]):
    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.task_crud: TaskCRUD = TaskCRUD(self.session)

    async def __call__(self, data: None = None) -> int:
        """Удаление устаревших задач."""
        return await self.task_crud.delete_tasks()
