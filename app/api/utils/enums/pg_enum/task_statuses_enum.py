from app.api.utils.enums.base_enum import BaseENUM


class TaskStatusesEnum(BaseENUM):
    IN_PROGRESS = 1
    FINISHED_SUCCESS = 2
    FAILED = 3
