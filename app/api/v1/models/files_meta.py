from uuid import UUID

from sqlalchemy import Integer
from sqlalchemy import String
from sqlalchemy import text
from sqlalchemy.orm import Mapped
from sqlalchemy.orm import mapped_column

from app.api.utils.enums.file_status import FileStatusEnum
from app.api.utils.sqlalchemy.annotated_fields import created_at_datetime
from app.api.utils.sqlalchemy.annotated_fields import deleted_at_datetime
from app.api.utils.sqlalchemy.annotated_fields import model_uuid
from app.api.utils.sqlalchemy.base_db_model import BaseDBModel


class FilesMeta(BaseDBModel):
    __tablename__ = 'files_meta'
    __table_args__ = {'schema': 'ruds'}

    id: Mapped[model_uuid]

    chat_id: Mapped[UUID] = mapped_column(
        nullable=False,
    )
    server_id: Mapped[UUID] = mapped_column(
        nullable=False,
    )
    user_id: Mapped[UUID] = mapped_column(
        nullable=False,
    )
    message_id: Mapped[UUID] = mapped_column(
        nullable=False,
    )

    filename: Mapped[str] = mapped_column(
        String(256),
        nullable=False,
    )
    mime_type: Mapped[str] = mapped_column(
        String(128),
        nullable=False,
    )
    hash: Mapped[str] = mapped_column(
        String(64),
        nullable=False,
    )
    size: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    status: Mapped[str] = mapped_column(
        nullable=False,
        server_default=text(FileStatusEnum.TEMP.value),
    )

    created_at: Mapped[created_at_datetime]
    deleted_at: Mapped[deleted_at_datetime]
