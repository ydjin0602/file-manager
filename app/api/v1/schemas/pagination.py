from pydantic import Field

from app.api.v1.schemas.base_schema import BaseSchema


class PaginationSchema(BaseSchema):
    cursor: str | None = Field(
        None,
        description='Курсор',
        examples=['base64_encoded_string'],
    )
