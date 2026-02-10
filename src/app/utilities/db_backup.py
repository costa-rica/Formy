"""
Database backup and restore utilities.

Backup:
  - Export every table to a CSV file
  - Bundle all CSVs into backup_YYYYMMDD_HHMMSS.zip
  - Store zip in {PATH_PROJECT_RESOURCES}/backups_db/

Restore:
  - Accept a zip containing the same CSVs
  - Truncate each table (respecting FK order) then bulk-insert rows
"""

from __future__ import annotations

import csv
import io
import zipfile
from datetime import datetime
from pathlib import Path
from typing import List

from loguru import logger
from sqlmodel import Session, text
from sqlalchemy.exc import OperationalError

from src.app.utilities import config

# ---------------------------------------------------------------------------
# Table definitions — ordered so FK children come after their parents.
# Restore must truncate in reverse order to respect FK relationships.
# ---------------------------------------------------------------------------
_TABLE_NAMES: List[str] = [
    "users",
    "surveyed_person",
    "questions",
    "responses",
    "contract_surveyed_person_questions_responses",
]


def _backups_dir() -> Path:
    base = config.PATH_PROJECT_RESOURCES
    if not base:
        raise RuntimeError("PATH_PROJECT_RESOURCES is not configured.")
    d = Path(base) / "backups_db"
    d.mkdir(parents=True, exist_ok=True)
    return d


# ---------------------------------------------------------------------------
# Backup
# ---------------------------------------------------------------------------
def create_backup(session: Session) -> Path:
    """
    Export all tables to CSVs, zip them, and save to the backups directory.
    Returns the path to the created zip file.
    """
    timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
    zip_name = f"backup_{timestamp}.zip"
    zip_path = _backups_dir() / zip_name

    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for table in _TABLE_NAMES:
            rows = session.exec(text(f"SELECT * FROM {table}")).all()  # type: ignore[arg-type]
            if not rows:
                # Write an empty CSV so the table is preserved in the archive
                zf.writestr(f"{table}.csv", "")
                continue

            buf = io.StringIO()
            writer = csv.writer(buf)
            # Column names from the result keys
            col_names = list(rows[0]._mapping.keys())
            writer.writerow(col_names)
            for row in rows:
                writer.writerow(list(row._mapping.values()))
            zf.writestr(f"{table}.csv", buf.getvalue())

    logger.info(f"Database backup created: {zip_path}")
    return zip_path


# ---------------------------------------------------------------------------
# Restore
# ---------------------------------------------------------------------------
def restore_backup(session: Session, zip_bytes: bytes) -> None:
    """
    Restore database from zip bytes.
    Truncates all tables (reverse FK order) then inserts rows from each CSV.
    """
    with zipfile.ZipFile(io.BytesIO(zip_bytes)) as zf:
        available = {Path(n).stem: n for n in zf.namelist() if n.endswith(".csv")}

        # Truncate in reverse FK order
        for table in reversed(_TABLE_NAMES):
            session.exec(text(f"DELETE FROM {table}"))  # type: ignore[arg-type]
        try:
            session.exec(text("UPDATE sqlite_sequence SET seq = 0"))  # type: ignore[arg-type]
        except OperationalError:
            # sqlite_sequence exists only when AUTOINCREMENT tables are present
            session.rollback()
        session.commit()

        # Insert in forward FK order
        for table in _TABLE_NAMES:
            csv_name = available.get(table)
            if csv_name is None:
                logger.warning(f"Restore: no CSV found for table '{table}' — skipping.")
                continue

            raw = zf.read(csv_name).decode("utf-8")
            if not raw.strip():
                continue  # empty table in backup

            reader = csv.DictReader(io.StringIO(raw))
            columns = reader.fieldnames or []
            if not columns:
                continue

            col_list = ", ".join(columns)
            placeholders = ", ".join(f":{c}" for c in columns)
            insert_sql = f"INSERT INTO {table} ({col_list}) VALUES ({placeholders})"

            existing_emails: set[str] = set()
            if table == "users" and "email" in columns:
                rows = session.exec(text("SELECT email FROM users")).all()  # type: ignore[arg-type]
                existing_emails = {str(r[0]).strip().lower() for r in rows if r and r[0]}

            for row_dict in reader:
                # Convert empty strings to None for nullable columns
                cleaned = {k: (v if v != "" else None) for k, v in row_dict.items()}
                if table == "users" and "email" in columns:
                    email = str(cleaned.get("email") or "").strip().lower()
                    if email and email in existing_emails:
                        continue
                    if email:
                        existing_emails.add(email)
                session.exec(text(insert_sql), params=cleaned)  # type: ignore[call-overload]

        session.commit()
        logger.info("Database restored from backup.")


# ---------------------------------------------------------------------------
# Backup file management
# ---------------------------------------------------------------------------
def list_backups() -> List[dict]:
    """Return a list of backup dicts: {name, size_kb, modified}."""
    try:
        backups_dir = _backups_dir()
    except RuntimeError:
        return []

    result = []
    for p in sorted(backups_dir.glob("backup_*.zip"), reverse=True):
        result.append(
            {
                "name": p.name,
                "size_kb": round(p.stat().st_size / 1024, 1),
                "modified": datetime.utcfromtimestamp(p.stat().st_mtime).strftime(
                    "%Y-%m-%d %H:%M:%S"
                ),
            }
        )
    return result


def get_backup_path(filename: str) -> Path:
    """Resolve and validate a backup filename against the backups directory."""
    backups_dir = _backups_dir()
    target = (backups_dir / filename).resolve()
    # Path-traversal guard
    if not str(target).startswith(str(backups_dir.resolve())):
        raise ValueError("Invalid backup filename.")
    if not target.exists():
        raise FileNotFoundError(f"Backup not found: {filename}")
    return target


def delete_backup(filename: str) -> None:
    """Delete a backup zip by filename."""
    path = get_backup_path(filename)
    path.unlink()
    logger.info(f"Backup deleted: {filename}")
