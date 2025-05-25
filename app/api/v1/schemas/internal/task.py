from datetime import datetime

from app.api.v1.schemas.base_schema import BaseSchema


class TaskSchema(BaseSchema):
    taskiq_id: str
    type_id: int
    status_id: int
    logs: str | None
    started_at: datetime
    finished_at: datetime | None


class UpdateTaskSchema(BaseSchema):
    status_id: int
    logs: str | None
    finished_at: datetime | None
