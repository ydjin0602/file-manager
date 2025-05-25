from sqlalchemy import Column
from sqlalchemy import UniqueConstraint
from sqlalchemy.orm import Mapped
from sqlalchemy.orm import mapped_column

from app.api.utils.sqlalchemy.annotated_fields import model_integer_id
from app.api.utils.sqlalchemy.base_db_model import BaseDBModel


class TaskTypeModel(BaseDBModel):
    __tablename__ = 'task_types'
    __table_args__ = (
        UniqueConstraint(
            Column('value'),
            name='task_type_unique',
        ),
        {'schema': 'ruds'},
    )

    id: Mapped[model_integer_id]
    value: Mapped[str] = mapped_column(nullable=False)
