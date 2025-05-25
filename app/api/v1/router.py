from fastapi import APIRouter

from app.api.v1.controllers.router import ROUTER as CLIENT_ROUTER

router = APIRouter()

router.include_router(CLIENT_ROUTER)
