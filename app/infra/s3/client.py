from uuid import UUID

from aiobotocore.client import AioBaseClient
from loguru import logger

from app.api.utils.exceptions import S3Error
from app.api.v1.schemas.file import UploadUrlSchema


class S3Client:
    def __init__(
        self,
        bucket_name: str,
        base_url: str,
        client: AioBaseClient,
        max_file_size: int,
        url_ttl: int,
        chunk_size: int,
    ) -> None:
        self.base_url = base_url
        self.bucket_name = bucket_name
        self.client = client
        self.max_file_size = max_file_size
        self.url_ttl = url_ttl
        self.chunk_size = chunk_size

    async def get_link(self, file_id: UUID) -> str:
        """Получить ссылку на файл."""
        return f'{self.base_url}/{self.bucket_name}/{file_id}'

    async def delete_file(self, file_id: UUID) -> None:
        """Удалить файл."""
        await self.client.delete_object(Bucket=self.bucket_name, Key=f'{file_id}')

    async def delete_files_bulk(self, file_ids: list[UUID]) -> None:
        """Массово удалить файлы (до 1000 за раз)."""

        # S3 позволяет удалить максимум 1000 объектов за раз
        if len(file_ids) > self.chunk_size:
            raise ValueError('Максимум 1000 файлов за один запрос')

        # Формируем список объектов для удаления
        objects_to_delete = [{'Key': f'{_id}'} for _id in file_ids]

        # Выполняем массовое удаление
        response = await self.client.delete_objects(
            Bucket=self.bucket_name,
            Delete={
                'Objects': objects_to_delete,
                'Quiet': False,  # Возвращать информацию о каждом удаленном объекте
            },
        )

        errors = response.get('Errors', [])
        if errors:
            logger.error(f'Ошибка при удалении файлов: {errors}')
            raise S3Error('Ошибка при удалении файлов.')

    async def generate_presigned_url(
        self,
        file_id: UUID,
        content_type: str,
    ) -> UploadUrlSchema:
        """Сгенерировать предподписанный URL для загрузки файла."""
        s3_key = f'{file_id}'

        response = await self.client.generate_presigned_post(
            Bucket=self.bucket_name,
            Key=s3_key,
            ExpiresIn=self.url_ttl,
            Fields={
                'Content-Type': content_type,
                'success_action_status': '201',
                'acl': 'public-read',
            },
            Conditions=[
                # FIXME: Это какая то хуйня, проверить нужно ли такое
                # дублирование из Fields
                ['content-length-range', 1, self.max_file_size],
                {'Content-Type': content_type},
                {'success_action_status': '201'},
                {'acl': 'public-read'},
            ],
        )
        return UploadUrlSchema.model_validate(response)

    # async def get_object_metadata(self, file_id: UUID) -> dict:
    #     """Получить метаданные объекта."""
    #     response = await self.client.head_object(
    #         Bucket=self.bucket_name, Key=f'{self.directory_name}/{file_id}'
    #     )
    #     return response

    async def get_file_hash(self, file_id: UUID) -> str:
        """Получить ETag файла."""
        response = await self.client.head_object(
            Bucket=self.bucket_name, Key=f'{file_id}'
        )

        # ETag = '"file_hash"' типа кавычки являются частью значения?
        return response.get('ETag').strip('"')
