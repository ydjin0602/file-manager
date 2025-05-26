from uuid import UUID

from sqlalchemy import CheckConstraint
from sqlalchemy import Column
from sqlalchemy import ForeignKey
from sqlalchemy import Index
from sqlalchemy import and_
from sqlalchemy import null
from sqlalchemy import or_
from sqlalchemy import text
from sqlalchemy.orm import Mapped
from sqlalchemy.orm import mapped_column

from app.api.utils.enums.file_status import FileStatusEnum
from app.api.utils.sqlalchemy.annotated_fields import created_at_datetime
from app.api.utils.sqlalchemy.annotated_fields import deleted_at_datetime
from app.api.utils.sqlalchemy.annotated_fields import model_uuid
from app.api.utils.sqlalchemy.base_db_model import BaseDBModel


class FileMetaModel(BaseDBModel):
    __tablename__ = 'files_meta'
    __table_args__ = (
        Index(
            'ix_files_meta_status_temp',
            'status_id',
            postgresql_where=text(f'status_id = {FileStatusEnum.TEMP.value}'),
        ),
        CheckConstraint(
            or_(
                # Только chat_id заполнен, остальные пустые
                and_(
                    Column('chat_id').is_not(null()),
                    Column('server_id').is_(null()),
                    Column('user_id').is_(null()),
                ),
                # Только server_id заполнен, остальные пустые
                and_(
                    Column('server_id').is_not(null()),
                    Column('chat_id').is_(null()),
                    Column('user_id').is_(null()),
                    Column('message_id').is_(null()),
                ),
                # Только user_id заполнен, остальные пустые
                and_(
                    Column('user_id').is_not(null()),
                    Column('chat_id').is_(null()),
                    Column('server_id').is_(null()),
                    Column('message_id').is_(null()),
                ),
            ),
            name='chk_files_meta_required_ids',
        ),
        {'schema': 'ruds'},
    )

    id: Mapped[model_uuid]

    url: Mapped[str] = mapped_column(
        nullable=True,
    )

    chat_id: Mapped[UUID] = mapped_column(
        nullable=True,
    )
    server_id: Mapped[UUID] = mapped_column(
        nullable=True,
    )
    user_id: Mapped[UUID] = mapped_column(
        nullable=True,
    )
    message_id: Mapped[UUID] = mapped_column(
        nullable=True,
    )

    filename: Mapped[str] = mapped_column(
        nullable=False,
    )
    mime_type: Mapped[str] = mapped_column(
        nullable=False,
    )
    hash: Mapped[str] = mapped_column(
        unique=True,
        nullable=True,
    )
    size: Mapped[int] = mapped_column(
        nullable=False,
    )

    status_id: Mapped[int] = mapped_column(
        ForeignKey('ruds.file_statuses.id', ondelete='CASCADE'),
        nullable=False,
        server_default=text(str(FileStatusEnum.TEMP.value)),
    )

    created_at: Mapped[created_at_datetime]
    deleted_at: Mapped[deleted_at_datetime]
