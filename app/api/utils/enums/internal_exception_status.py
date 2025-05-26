from app.api.utils.enums.base_enum import BaseENUM


class InternalErrorEnum(BaseENUM):
    INTERNAL_ERROR = 'internal_error'

    BAD_REQUEST = 'bad_request'

    UNAUTHORIZED = 'unauthorized'

    FILE_HASH_ERROR = 'file_hash_error'

    S3_ERROR = 's3_error'
