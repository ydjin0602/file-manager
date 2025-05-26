from collections.abc import Sequence
from datetime import UTC
from datetime import datetime
from datetime import timedelta
from uuid import UUID

from sqlalchemy import delete
from sqlalchemy import select

from app.api.utils.enums.file_status import FileStatusEnum
from app.api.v1.crud.base_crud import BaseCRUD
from app.api.v1.models.files_meta import FileMetaModel


class FileMetaCRUD(BaseCRUD[FileMetaModel]):
    async def get_by_hash(self, _hash: str) -> FileMetaModel:
        """Метод получения метаданных файла по хешу."""
        stmt = await self.db.execute(
            select(
                FileMetaModel,
            ).where(
                FileMetaModel.hash == _hash,
                FileMetaModel.status_id == FileStatusEnum.PERMANENT.value,
            )
        )
        return stmt.scalars().first()

    async def get_temp_by_offset(
        self,
        offset_id: int,
        limit: int,
    ) -> Sequence[FileMetaModel]:
        """Получает значения по limit с пагинацией по offset_id."""
        return (
            (
                await self.db.execute(
                    select(self.model)
                    .where(
                        self.model.id > offset_id,
                        self.model.status_id == FileStatusEnum.TEMP.value,
                        self.model.created_at < datetime.now(UTC) - timedelta(days=1),
                    )
                    .order_by(self.model.id)
                    .limit(limit)
                )
            )
            .scalars()
            .all()
        )

    async def bulk_delete(self, file_ids: list[UUID]) -> None:
        """Удаляет файлы по айдишникам."""
        await self.db.execute(delete(self.model).where(self.model.id.in_(file_ids)))
