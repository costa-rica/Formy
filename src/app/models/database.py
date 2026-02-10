"""
Database engine and session management using SQLModel / SQLite.
"""

from __future__ import annotations

from pathlib import Path
from typing import Generator

from sqlmodel import SQLModel, Session, create_engine

from src.app.utilities import config

# ---------------------------------------------------------------------------
# Engine
# ---------------------------------------------------------------------------
_db_path = Path(config.PATH_PROJECT_RESOURCES or ".") / "formy.db"
_db_path.parent.mkdir(parents=True, exist_ok=True)

DATABASE_URL = f"sqlite:///{_db_path}"

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False},
    echo=config.DEBUG,
)


# ---------------------------------------------------------------------------
# Table creation (called once at startup)
# ---------------------------------------------------------------------------
def create_db_and_tables() -> None:
    """Create all tables defined via SQLModel metadata."""
    # Import models here so their metadata is registered before create_all
    import src.app.models.user  # noqa: F401
    import src.app.models.surveyed_person  # noqa: F401
    import src.app.models.question  # noqa: F401
    import src.app.models.response  # noqa: F401
    import src.app.models.junction  # noqa: F401

    SQLModel.metadata.create_all(engine)


# ---------------------------------------------------------------------------
# Session dependency (use with FastAPI Depends)
# ---------------------------------------------------------------------------
def get_session() -> Generator[Session, None, None]:
    with Session(engine) as session:
        yield session
