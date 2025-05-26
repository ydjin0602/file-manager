from sqlalchemy.ext.asyncio import AsyncSession

from app.api.utils.usecase import Usecase
from app.api.v1.crud.file_meta import FileMetaCRUD
from app.api.v1.schemas.file import CreateFileMetaSchema
from app.api.v1.schemas.file import UploadUrlSchema
from app.infra.s3.client import S3Client


class GenerateUploadUrlUsecase(Usecase[CreateFileMetaSchema, UploadUrlSchema]):
    """Usecase для загрузки файла."""

    def __init__(
        self,
        session: AsyncSession,
        s3_client: S3Client,
    ) -> None:
        self.session = session
        self.file_meta_crud: FileMetaCRUD = FileMetaCRUD(self.session)
        self.s3_client = s3_client

    async def __call__(self, data: CreateFileMetaSchema) -> UploadUrlSchema:
        """Сгенерировать URL для загрузки файла."""

        file_meta = await self.file_meta_crud.create(
            obj_in=data,
        )

        return await self.s3_client.generate_presigned_url(
            file_id=file_meta.id,
            content_type=data.mime_type,
        )
