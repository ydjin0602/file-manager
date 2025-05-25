from collections import ChainMap
from typing import Any

from app.api.utils.enums.file_status import FileStatusEnum
from app.api.utils.usecase import Usecase


class GetEnumsUsecase(Usecase[None, ChainMap[str, dict[str, Any]]]):
    async def __call__(self, data: None = None) -> ChainMap[str, dict[str, Any]]:
        """Получение Enum для использования на фронте."""
        enum_list = [
            FileStatusEnum,
        ]

        return ChainMap(*[item.to_dict() for item in enum_list])
