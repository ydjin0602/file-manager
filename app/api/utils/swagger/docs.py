from fastapi import APIRouter
from fastapi import Depends
from fastapi import Request

from app.api.dependencies.security import authenticate_by_api_key
from app.config import config

ROUTER = APIRouter(dependencies=[Depends(authenticate_by_api_key)])


@ROUTER.get(config.swagger.openapi_uri, include_in_schema=False)
async def get_custom_openapi(
    request: Request,
) -> dict:
    """Получение openapi.json."""
    return request.app.openapi_schema
