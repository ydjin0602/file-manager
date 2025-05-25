import base64
import binascii

from typing import TypeVar

import msgpack

from pydantic import ValidationError

from app.api.utils.exceptions import BadCursorError
from app.api.v1.schemas.base_schema import BaseSchema

TSchema = TypeVar('TSchema', bound=BaseSchema)


class PaginationService:
    def decode_cursor(self, cursor: str, schema: type[TSchema]) -> TSchema:
        """Закодировать курсор."""

        try:
            decoded_bytes = base64.urlsafe_b64decode(cursor)
            data = msgpack.unpackb(decoded_bytes, raw=False)
            result = schema.model_validate(data)

        except (binascii.Error, ValidationError, ValueError) as e:
            raise BadCursorError from e

        return result

    def encode_cursor(self, data: TSchema) -> str:
        """Раскодировать курсор."""
        packed_data = msgpack.packb(dict(data.model_dump(by_alias=True, mode='json')))
        return base64.urlsafe_b64encode(packed_data).decode('utf-8')
