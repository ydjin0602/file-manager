from hmac import compare_digest
from typing import Annotated

from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials
from fastapi.security import HTTPBearer

from app.api.utils.exceptions import ForbiddenError
from app.config import config

bearer_security = HTTPBearer(auto_error=False)


async def authenticate_by_api_key(
    credentials: Annotated[HTTPAuthorizationCredentials, Depends(bearer_security)],
) -> None:
    """Авторизация по API Ключу из конфига."""
    if not credentials or not compare_digest(
        credentials.credentials,
        config.auth.api_key,
    ):
        raise ForbiddenError
