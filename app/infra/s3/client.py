import io


class S3Client:
    def __init__(
        self, bucket_name: str, base_url: str, client, directory_name: str
    ) -> None:
        self.base_url = base_url
        self.bucket_name = bucket_name
        self.directory_name = directory_name
        self.client = client

    async def get_link(self, path: str) -> str:
        """Получить ссылку на файл."""
        return f'{self.base_url}/{self.bucket_name}/{self.directory_name}/{path}'

    async def delete_file(self, path: str) -> None:
        """Удалить файл."""
        await self.client.delete_object(
            Bucket=self.bucket_name, Key=f'{self.directory_name}/{path}'
        )

    async def upload_file(self, path: str, data: io.IOBase) -> None:
        """Загрузить файл."""
        await self.client.put_object(
            Body=data,
            Bucket=self.bucket_name,
            Key=f'{self.directory_name}/{path}',
        )
