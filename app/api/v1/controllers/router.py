from fastapi import APIRouter

from app.api.v1.controllers.enum import ROUTER as ENUM_ROUTER
from app.api.v1.controllers.file import ROUTER as FILE_ROUTER

ROUTER = APIRouter()

ROUTER.include_router(ENUM_ROUTER, prefix='/enum', tags=['Files|Enum'])
ROUTER.include_router(FILE_ROUTER, prefix='/file', tags=['Files|File'])
