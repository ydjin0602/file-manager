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
