from fastapi import APIRouter

from app.api.v1.controllers.enum import ROUTER as ENUM_ROUTER

ROUTER = APIRouter()

ROUTER.include_router(ENUM_ROUTER, prefix='/enum', tags=['Client|Enum'])
