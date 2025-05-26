from collections.abc import AsyncGenerator
from collections.abc import Sequence

from loguru import logger
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.utils.usecase import Usecase
from app.api.v1.crud.file_meta import FileMetaCRUD
from app.api.v1.models.files_meta import FileMetaModel
from app.config import config
from app.infra.s3.client import S3Client


class DeleteTempFilesUsecase(Usecase[None, int]):
    """Usecase для удаления временных файлов."""

    def __init__(
        self,
        session: AsyncSession,
        s3_client: S3Client,
    ) -> None:
        self.session = session
        self.file_meta_crud: FileMetaCRUD = FileMetaCRUD(self.session)
        self.s3_client = s3_client

    async def __call__(self, data: None = None) -> int:
        """Удалить временные файлы."""
        delete_files_count = 0

        async for files in self._iterate_files():
            await self.s3_client.delete_files_bulk(
                file_ids=[file.id for file in files],
            )

            await self.file_meta_crud.bulk_delete(
                file_ids=[file.id for file in files],
            )

            delete_files_count += len(files)
            logger.info(f'Удалено {delete_files_count} временных файлов.')

        return delete_files_count

    async def _iterate_files(self) -> AsyncGenerator[Sequence[FileMetaModel], None]:
        """Итерировать файлы."""

        offset_id = 0
        while files := await self.file_meta_crud.get_temp_by_offset(
            offset_id=offset_id,
            limit=config.delete_temp_files_limit,
        ):
            yield files

            offset_id = files[-1].id
