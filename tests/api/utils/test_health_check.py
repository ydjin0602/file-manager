import random

from httpx import AsyncClient
from starlette.status import HTTP_200_OK
from starlette.status import HTTP_405_METHOD_NOT_ALLOWED


class TestHealthCheck:
    async def test_health_check(self, unauthenticated_client: AsyncClient):
        response = await unauthenticated_client.get('/health/')
        assert response.status_code == HTTP_200_OK
        assert response.text == 'OK'

    async def test_health_check_fail(self, unauthenticated_client: AsyncClient):
        method = random.choice(['POST', 'PUT', 'DELETE'])
        response = await unauthenticated_client.request(method=method, url='/health/')
        assert response.status_code == HTTP_405_METHOD_NOT_ALLOWED
        assert response.json()['detail'] == 'Method Not Allowed'
