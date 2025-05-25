from datetime import UTC
from datetime import datetime
from typing import Annotated
from uuid import UUID

from sqlalchemy import DateTime
from sqlalchemy import func
from sqlalchemy.orm import mapped_column

model_uuid = Annotated[
    UUID,
    mapped_column(
        primary_key=True, nullable=False, server_default=func.gen_random_uuid()
    ),
]

model_integer_id = Annotated[
    int, mapped_column(primary_key=True, nullable=False, autoincrement=True)
]

created_at_datetime = Annotated[
    datetime,
    mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False),
]
updated_at_datetime = Annotated[
    datetime | None,
    mapped_column(
        DateTime(timezone=True),
        onupdate=lambda: datetime.now(tz=UTC),
        nullable=True,
        server_default=func.now(),
    ),
]
deleted_at_datetime = Annotated[
    datetime | None, mapped_column(DateTime(timezone=True), nullable=True)
]
