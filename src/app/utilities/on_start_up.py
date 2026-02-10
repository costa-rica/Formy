"""
Startup utilities for database and admin bootstrap.
"""

from __future__ import annotations

from datetime import datetime

from sqlmodel import Session, select

from src.app.models.database import create_db_and_tables, engine
from src.app.models.user import User
from src.app.utilities import config
from src.app.utilities.auth import hash_password


def check_database() -> None:
    """Ensure the database and tables exist."""
    create_db_and_tables()


def _default_admin_username(email: str) -> str:
    local_part = email.split("@", 1)[0].strip()
    return local_part or "admin"


def create_admin_user() -> None:
    """Ensure admin user(s) exist from EMAIL_ADMIN_USER env var."""
    admin_emails = [e.strip().lower() for e in config.ALLOWED_ADMIN_EMAILS if e.strip()]
    if not admin_emails:
        return

    with Session(engine) as session:
        for email in admin_emails:
            user = session.exec(select(User).where(User.email == email)).first()
            if user:
                updated = False
                if not user.is_admin:
                    user.is_admin = True
                    updated = True
                if not user.email_verified:
                    user.email_verified = True
                    updated = True
                if updated:
                    user.updated_at = datetime.utcnow()
                    session.add(user)
                    session.commit()
                continue

            user = User(
                username=_default_admin_username(email),
                email=email,
                password=hash_password("test"),
                is_admin=True,
                email_verified=True,
            )
            session.add(user)
            session.commit()
