from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped
from sqlalchemy.orm import mapped_column

from app.api.utils.sqlalchemy.annotated_fields import created_at_datetime
from app.api.utils.sqlalchemy.annotated_fields import model_uuid
from app.api.utils.sqlalchemy.annotated_fields import updated_at_datetime
from app.api.utils.sqlalchemy.base_db_model import BaseDBModel


class TaskModel(BaseDBModel):
    __tablename__ = 'tasks'
    __table_args__ = {'schema': 'ruds'}

    id: Mapped[model_uuid]
    taskiq_id: Mapped[str] = mapped_column(nullable=False, unique=True)
    type_id: Mapped[int] = mapped_column(
        ForeignKey('ruds.task_types.id', ondelete='CASCADE'),
        nullable=False,
    )
    status_id: Mapped[int] = mapped_column(
        ForeignKey('ruds.task_statuses.id', ondelete='CASCADE'),
        nullable=False,
    )

    logs: Mapped[str] = mapped_column(nullable=True)

    started_at: Mapped[created_at_datetime]
    finished_at: Mapped[updated_at_datetime]
