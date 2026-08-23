from collections.abc import AsyncGenerator, Generator

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy import Engine
from sqlmodel import Session

from app.config import Settings
from app.db import check_admin_path_conflicts, get_session
from app.main import create_app
from app.models.operation import Operation


@pytest_asyncio.fixture
async def custom_admin_client(engine: Engine) -> AsyncGenerator[AsyncClient]:
    """A client backed by its own app instance configured with a non-default admin_path,
    so it doesn't affect the process-wide `app` singleton other tests rely on."""
    custom_app = create_app(Settings(admin_path="/secret-panel/"))

    def _get_session_override() -> Generator[Session]:
        with Session(engine) as session:
            yield session

    custom_app.dependency_overrides[get_session] = _get_session_override
    transport = ASGITransport(app=custom_app)
    async with AsyncClient(transport=transport, base_url="https://testserver") as ac:
        yield ac


async def test_admin_path_env_var_moves_admin_routes(custom_admin_client: AsyncClient) -> None:
    response = await custom_admin_client.get("/secret-panel/api/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


async def test_default_admin_path_is_no_longer_mounted(custom_admin_client: AsyncClient) -> None:
    response = await custom_admin_client.get("/_admin/api/health")
    assert response.status_code != 200


def test_admin_path_clean_strips_slashes_and_falls_back_to_default() -> None:
    assert Settings(admin_path="/secret-panel/").admin_path_clean == "secret-panel"
    assert Settings(admin_path="").admin_path_clean == "_admin"
    assert Settings(admin_path="/").admin_path_clean == "_admin"
    assert Settings().admin_path_clean == "_admin"


def test_check_admin_path_conflicts_raises_for_active_operation(engine: Engine) -> None:
    with Session(engine) as session:
        session.add(
            Operation(
                operation_id="op1",
                method="GET",
                path="/secret-panel/users",
                is_active=True,
            )
        )
        session.commit()

    with pytest.raises(RuntimeError, match="secret-panel"):
        check_admin_path_conflicts(engine, "secret-panel")


def test_check_admin_path_conflicts_ignores_inactive_operation(engine: Engine) -> None:
    with Session(engine) as session:
        session.add(
            Operation(
                operation_id="op1",
                method="GET",
                path="/secret-panel/users",
                is_active=False,
            )
        )
        session.commit()

    check_admin_path_conflicts(engine, "secret-panel")


def test_check_admin_path_conflicts_ignores_non_matching_operation(engine: Engine) -> None:
    with Session(engine) as session:
        session.add(
            Operation(
                operation_id="op1",
                method="GET",
                path="/users",
                is_active=True,
            )
        )
        session.commit()

    check_admin_path_conflicts(engine, "secret-panel")
