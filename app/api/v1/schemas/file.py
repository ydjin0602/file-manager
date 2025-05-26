from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import Field

from app.api.utils.enums.file_status import FileStatusEnum
from app.api.v1.schemas.base_schema import BaseSchema


class CreateFileMetaSchema(BaseSchema):
    chat_id: UUID | None = Field(default=None, description='ID чата')
    server_id: UUID | None = Field(default=None, description='ID сервера')
    user_id: UUID | None = Field(default=None, description='ID пользователя')
    message_id: UUID | None = Field(default=None, description='ID сообщения')
    filename: str = Field(description='Имя файла')
    mime_type: str = Field(description='Тип MIME')
    size: int = Field(description='Размер файла')
    status_id: Literal[  # type: ignore
        *FileStatusEnum.values()
    ] = Field(
        default=FileStatusEnum.TEMP.value,
        description='Статус файла. TEMP=1, PERMANENT=2',
    )


class AcceptFileSchema(BaseSchema):
    id: UUID


class FileMetaSchema(BaseSchema):
    id: UUID = Field(description='ID файла')
    url: str = Field(description='Ссылка на файл')
    chat_id: UUID | None = Field(default=None, description='ID чата')
    server_id: UUID | None = Field(default=None, description='ID сервера')
    user_id: UUID | None = Field(default=None, description='ID пользователя')
    message_id: UUID | None = Field(default=None, description='ID сообщения')
    filename: str = Field(description='Имя файла')
    mime_type: str = Field(description='Тип MIME')
    size: int = Field(description='Размер файла')
    status_id: Literal[  # type: ignore
        *FileStatusEnum.values()
    ] = Field(description='Статус файла')
    created_at: datetime = Field(description='Время создания файла')


class UpdateFileMetaSchema(BaseSchema):
    hash: str = Field(description='Хеш файла')
    status_id: Literal[  # type: ignore
        *FileStatusEnum.values()
    ] = Field(description='Статус файла')
    url: str = Field(description='Ссылка на файл')


class UploadUrlSchema(BaseSchema):
    url: str
    fields: dict
