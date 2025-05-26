from sqlalchemy.ext.asyncio import AsyncSession

from app.api.utils.enums.file_status import FileStatusEnum
from app.api.utils.exceptions import FileHashError
from app.api.utils.usecase import Usecase
from app.api.v1.crud.file_meta import FileMetaCRUD
from app.api.v1.models.files_meta import FileMetaModel
from app.api.v1.schemas.file import AcceptFileSchema
from app.api.v1.schemas.file import UpdateFileMetaSchema
from app.config import config
from app.infra.s3.client import S3Client


class AcceptFileUsecase(Usecase[AcceptFileSchema, FileMetaModel]):
    """Usecase для подтверждения файла."""

    def __init__(
        self,
        session: AsyncSession,
        s3_client: S3Client,
    ) -> None:
        """Инициализировать usecase."""
        self.session = session
        self.file_meta_crud: FileMetaCRUD = FileMetaCRUD(self.session)
        self.s3_client = s3_client

    async def __call__(self, data: AcceptFileSchema) -> FileMetaModel:
        """Подтвердить использование файла."""
        file_hash = await self.s3_client.get_file_hash(file_id=data.id)

        if not file_hash:
            raise FileHashError

        file_meta = await self.file_meta_crud.get_by_hash(file_hash)

        if not file_meta:
            file_meta = await self.file_meta_crud.update(
                _id=data.id,
                obj_in=UpdateFileMetaSchema(
                    hash=file_hash,
                    status_id=FileStatusEnum.PERMANENT.value,
                    url=config.s3.file_url_template.format(file_id=data.id),
                ),
            )

        return file_meta
