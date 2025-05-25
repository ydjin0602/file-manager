from collections import ChainMap

from app.api.v1.usecases.enum.get import GetEnumsUsecase


class TestGetEnums:
    async def test_get_enums(self):
        usecase = GetEnumsUsecase()

        result = await usecase()

        assert isinstance(result, ChainMap)
        assert all(map(lambda v: v.endswith('Enum'), result.keys()))
