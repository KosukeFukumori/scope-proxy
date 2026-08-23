from collections.abc import Generator

from sqlalchemy import Engine
from sqlmodel import Session, create_engine, select

from app import (
    models,  # noqa: F401  needed to register tables on SQLModel.metadata (used in tests)
)
from app.config import settings
from app.migration_runner import run_migrations
from app.models.operation import Operation
from app.models.user import User

engine = create_engine(
    settings.database_url,
    connect_args={"check_same_thread": False}
    if settings.database_url.startswith("sqlite")
    else {},
)


def init_db() -> None:
    """Run migrations to bring the DB schema up to date, then bootstrap the
    initial admin user from ADMIN_USERNAME / ADMIN_PASSWORD_HASH if configured
    and no user exists yet.
    """
    run_migrations(engine)
    check_admin_path_conflicts(engine, settings.admin_path_clean)
    bootstrap_admin_user(engine, settings.admin_username, settings.admin_password_hash)


def check_admin_path_conflicts(engine: Engine, admin_path: str) -> None:
    """Refuse to start if ADMIN_PATH collides with an already-registered, active
    upstream operation.

    Without this check, such a collision would only surface at the next schema
    sync: schema_sync.sync_operations would silently exclude the conflicting
    operation as an admin-path conflict and mark it inactive, breaking
    already-issued tokens with no obvious error message pointing at the real
    cause. Failing fast at startup instead makes the operator fix ADMIN_PATH
    (or the conflicting operation) before it can cause an outage.
    """
    admin_prefix = f"/{admin_path}"
    with Session(engine) as session:
        conflicting = session.exec(
            select(Operation).where(
                Operation.is_active,
                Operation.path.startswith(admin_prefix),  # type: ignore[attr-defined]
            )
        ).all()

    if conflicting:
        paths = ", ".join(sorted(f"{op.method} {op.path}" for op in conflicting))
        raise RuntimeError(
            f"ADMIN_PATH={admin_path!r} conflicts with already-registered, active upstream "
            f"operation(s): {paths}. Choose an ADMIN_PATH that doesn't overlap with real "
            "upstream paths, or deactivate/remove those operations first."
        )


def bootstrap_admin_user(engine: Engine, admin_username: str | None, admin_password_hash: str | None) -> None:
    """Create the initial admin user from env-provided credentials.

    A no-op unless both values are set and no user exists yet. admin_password_hash
    must already be a bcrypt hash (see README), not a plaintext password.
    """
    if not (admin_username and admin_password_hash):
        return

    with Session(engine) as session:
        if session.exec(select(User)).first() is not None:
            return

        user = User(username=admin_username.strip(), password_hash=admin_password_hash)
        session.add(user)
        session.commit()


def get_session() -> Generator[Session]:
    with Session(engine) as session:
        yield session
