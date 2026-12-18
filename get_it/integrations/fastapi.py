"""Optional FastAPI helpers.

FastAPI is imported only when this module is imported. Install the optional
extra with ``pip install getit-python[fastapi]``.
"""

from __future__ import annotations

from typing import Any, Callable, Type, TypeVar

from ..container import Container

T = TypeVar("T")


class GetItFastAPI:
    """Application-lifespan adapter for an application-owned container."""

    def __init__(self, container: Container) -> None:
        self.container = container

    async def __aenter__(self) -> "GetItFastAPI":
        return self

    async def __aexit__(self, exc_type: Any, exc: Any, tb: Any) -> None:
        await self.container.aclose()


def depends(container: Container, dependency: Type[T]) -> Callable[[], Any]:
    """Return an async dependency callable suitable for ``fastapi.Depends``."""

    async def resolve() -> T:
        return await container.async_get(dependency)

    return resolve


def add_request_scope_middleware(app: Any, container: Container) -> Any:
    """Install one task-local container scope around each HTTP request.

    The middleware must be installed before serving requests. Dependencies
    resolved through the container then share scoped values during one request,
    and owned scoped values are disposed after the response is complete.
    """

    @app.middleware("http")
    async def request_scope(request: Any, call_next: Callable[..., Any]) -> Any:
        async with container.scope("request"):
            return await call_next(request)

    return app
