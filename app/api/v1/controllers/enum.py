from collections import ChainMap
from typing import Any

from fastapi import APIRouter
from fastapi import Depends

from app.api.dependencies.usecase import get_enums_scope
from app.api.v1.usecases.enum.get import GetEnumsUsecase

ROUTER = APIRouter()


@ROUTER.get(
    '/',
    response_model=dict[str, dict[str, Any]],
    name='Метод для получения всех фронтовых или дефолтных енамок',
    description='Метод для получения всех фронтовых или дефолтных енамок',
)
async def get_all_enums(
    usecase: GetEnumsUsecase = Depends(get_enums_scope),
) -> ChainMap[str, dict[str, Any]]:
    """Метод для получения всех фронтовых или дефолтных енамок."""
    return await usecase()
