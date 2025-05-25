from datetime import UTC
from datetime import datetime
from datetime import timedelta

from asyncpg import ForeignKeyViolationError
from asyncpg import UniqueViolationError
from sqlalchemy import delete
from sqlalchemy import update
from sqlalchemy.exc import IntegrityError

from app.api.utils.exceptions import DatabaseError
from app.api.utils.exceptions import NotFoundError
from app.api.utils.exceptions import UniqueError
from app.api.v1.crud.base_crud import BaseCRUD
from app.api.v1.crud.base_crud import UpdateSchemaType
from app.api.v1.models.task.task import TaskModel


class TaskCRUD(BaseCRUD[TaskModel]):
    async def update_by_taskiq_id(
        self,
        *,
        taskiq_id: str,
        obj_in: UpdateSchemaType,
        except_fields: list[str] | None = None,
        only_fields: list[str] | None = None,
    ) -> None:
        """Обновляем запись по айди.

        Args:
            taskiq_id: int - айди taskiq задачи
            obj_in: - схема c данными для обновления
            except_fields: list[str] | None - поля, которые необходимо проигнорировать
            only_fields: list[str] | None - поля, которые необходимо включить
        Returns:
            Row | RowMapping

        Raises:
            NotFoundError, UniqueError, DatabaseError
        """

        stmt = (
            update(self.model)
            .values(
                **obj_in.model_dump(
                    exclude_unset=True, include=only_fields, exclude=except_fields
                )
            )
            .where(self.model.taskiq_id == taskiq_id)
        )

        try:
            result = await self.db.execute(stmt)
            if result.rowcount != 1:
                raise NotFoundError(message=f'Задача c {taskiq_id=} не найдена!')
            await self.db.flush()
        except IntegrityError as e:
            match e.orig.sqlstate:
                case ForeignKeyViolationError.sqlstate:
                    raise NotFoundError(
                        message='Вы пытаетесь прикрепить foreign key к таблице, '
                        'в которой нет такого id',
                    ) from e
                case UniqueViolationError.sqlstate:
                    raise UniqueError(model_name=self.model.__name__) from e
                case _:
                    raise DatabaseError(
                        message=str(e),
                    ) from e

    async def delete_tasks(self) -> int:
        """Удаление задач, которым больше месяца."""
        month_ago_datetime = datetime.now(tz=UTC) - timedelta(days=30)
        result = await self.db.execute(
            delete(
                self.model,
            ).where(self.model.started_at < month_ago_datetime)
        )

        return result.rowcount
