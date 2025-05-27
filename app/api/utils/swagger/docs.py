from fastapi import APIRouter
from starlette.responses import HTMLResponse

from app.api.utils.swagger.ui import get_swagger_ui_html
from app.config import config

ROUTER = APIRouter()


@ROUTER.get('/docs', include_in_schema=False)
async def custom_swagger_ui_html() -> HTMLResponse:
    """Генерация кастомного html для сваггера."""
    return get_swagger_ui_html(
        openapi_url=config.swagger.openapi_uri,
        custom_js_url='https://unpkg.com/swagger-ui-plugin-hierarchical-tags',
        swagger_ui_parameters={
            'defaultModelsExpandDepth': -1,  # убирает раздел со схемами внизу
            'displayRequestDuration': True,
        },
    )
