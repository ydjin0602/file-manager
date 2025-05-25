from collections.abc import Callable
from collections.abc import Coroutine
from typing import Any
from typing import Generic
from typing import TypeVar
from typing import cast

from starlette.requests import HTTPConnection
from taskiq import Context
from taskiq import TaskiqDepends

from app.api.utils.exceptions import UndefinedDependencyError
from app.config import config

T = TypeVar('T')


def determine_name(key: type[T] | str) -> str:
    """Узнает имя зависимости по хинту или сроке."""
    match key:
        case type():
            return key.__name__.lower()
        case str():
            return key
        case _:
            raise UndefinedDependencyError(tp=key, dependency_key=key)


class DependencyKey(Generic[T]):
    __slots__ = ('key', 'instance')

    def __init__(
        self,
        instance: T,
        tp: type[T] | None = None,
        dependency_key: str | None = None,
    ) -> None:
        self.key = determine_name(dependency_key if dependency_key is not None else tp)
        self.instance = instance

    def __call__(self) -> T:
        """Возвращает зависимость."""
        return self.instance


class LazyDependencyKey(Generic[T]):
    __slots__ = ('key', 'instance', 'tp', 'args', 'kwargs')

    def __init__(
        self,
        tp: type[T] | None = None,
        dependency_key: str | None = None,
        *args,
        **kwargs,
    ) -> None:
        self.key = determine_name(dependency_key if dependency_key is not None else tp)
        self.tp = tp
        self.args = args
        self.kwargs = kwargs
        self.instance: T | None = None

    def __call__(self) -> T:
        """Конструирует и возвращает зависимость."""
        if self.instance is None:
            self.instance = self.tp(*self.args, **self.kwargs)
        return self.instance


def dependency_getter(
    tp: type[T], dependency_key: str | None = None
) -> (
    Callable[[HTTPConnection], Coroutine[Any, Any, T]]
    | Callable[[Context], Coroutine[Any, Any, T]]
):
    """Utility функция для удобного получения зависимости.

    Работает только для простых случаев, когда надо просто
    вытащить зависимость из стейта.
    """
    key = determine_name(dependency_key if dependency_key is not None else tp)

    async def getter(request: HTTPConnection = TaskiqDepends()) -> T:
        return cast(
            T,
            getattr(request.state, key)(),
        )

    async def taskiq_getter(context: Context = TaskiqDepends()) -> T:
        return cast(T, getattr(context.state, key)())

    if config.common.main_process:
        return getter
    else:
        return taskiq_getter
