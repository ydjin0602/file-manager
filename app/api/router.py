from fastapi import APIRouter
from starlette import status

from app.api.utils.health_check import router as health_check_router
from app.api.utils.swagger.default_response import get_responses
from app.api.utils.swagger.docs import ROUTER as DOCS_ROUTER
from app.api.v1.router import router as v1_router

ROUTER = APIRouter(responses=get_responses([status.HTTP_422_UNPROCESSABLE_ENTITY]))

ROUTER.include_router(v1_router, prefix='/api/v1')
ROUTER.include_router(health_check_router, prefix='/health')
ROUTER.include_router(DOCS_ROUTER)
