from fastapi import APIRouter

from app.api.v1.controllers.auth.router import ROUTER as AUTH_ROUTER
from app.api.v1.controllers.chat.router import ROUTER as CHAT_ROUTER
from app.api.v1.controllers.direct.router import ROUTER as DIRECT_ROUTER
from app.api.v1.controllers.enum import ROUTER as ENUM_ROUTER
from app.api.v1.controllers.server.router import ROUTER as SERVER_ROUTER
from app.api.v1.controllers.user.router import ROUTER as USER_ROUTER
from app.api.v1.controllers.websocket.router import ROUTER as WS_ROUTER

ROUTER = APIRouter()

ROUTER.include_router(WS_ROUTER)
ROUTER.include_router(ENUM_ROUTER, prefix='/enum', tags=['Client|Enum'])
ROUTER.include_router(AUTH_ROUTER, prefix='/auth', tags=['Client|Auth'])
ROUTER.include_router(USER_ROUTER)
ROUTER.include_router(CHAT_ROUTER)
ROUTER.include_router(DIRECT_ROUTER)
ROUTER.include_router(SERVER_ROUTER)
