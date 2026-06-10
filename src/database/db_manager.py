"""SQLite database manager.

This module manages persistence of password strength *report metadata*.
It never stores raw passwords.
"""

from __future__ import annotations

import sqlite3
from contextlib import closing
from pathlib import Path
from typing import Any, Dict, List, TypedDict

from ..utils.config import DATABASE_PATH


class PasswordReportRow(TypedDict, total=False):
    """Typed representation of a row returned from the database."""

    id: int
    password_length: int
    zxcvbn_score: int
    entropy_bits: float
    breach_count: int
    crack_time: str
    checked_at: str


def _ensure_sqlite_file(db_path: Path) -> None:
    """Ensure the DB path is a usable SQLite database.

    If the path exists but is not a valid SQLite DB, it will be deleted.
    """

    db_path.parent.mkdir(parents=True, exist_ok=True)

    if db_path.exists():
        try:
            with closing(sqlite3.connect(str(db_path))) as probe_conn:
                probe_conn.execute("PRAGMA schema_version")
        except sqlite3.DatabaseError:
            try:
                db_path.unlink()
            except OSError:
                pass

    db_path.touch(exist_ok=True)


def initialize_database() -> None:
    """Create required tables if they do not exist."""

    db_path = Path(DATABASE_PATH)
    _ensure_sqlite_file(db_path)

    db_path.parent.mkdir(parents=True, exist_ok=True)

    with closing(sqlite3.connect(str(db_path))) as conn:
        with closing(conn.cursor()) as cursor:
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS password_reports (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    password_length INTEGER,
                    zxcvbn_score INTEGER,
                    entropy_bits REAL,
                    breach_count INTEGER,
                    crack_time TEXT,
                    checked_at TEXT
                )
                """
            )
        conn.commit()


def save_report(report: Dict[str, Any]) -> int:
    """Save a report to the database (metadata only; never store passwords).

    Args:
        report: Dictionary containing the report fields.

    Returns:
        The inserted row id.
    """

    initialize_database()

    db_path = Path(DATABASE_PATH)

    fields = [
        "password_length",
        "zxcvbn_score",
        "entropy_bits",
        "breach_count",
        "crack_time",
        "checked_at",
    ]

    values = [report.get(k) if report.get(k) is not None else "" for k in fields]

    with closing(sqlite3.connect(str(db_path))) as conn:
        with closing(conn.cursor()) as cursor:
            cursor.execute(
                """
                INSERT INTO password_reports (
                    password_length,
                    zxcvbn_score,
                    entropy_bits,
                    breach_count,
                    crack_time,
                    checked_at
                ) VALUES (?, ?, ?, ?, ?, ?)
                """,
                values,
            )
            conn.commit()
            return int(cursor.lastrowid)


def get_history(limit: int = 50) -> List[PasswordReportRow]:
    """Fetch recent report history.

    Args:
        limit: Maximum number of rows to return.

    Returns:
        List of rows as dictionaries.
    """

    initialize_database()

    db_path = Path(DATABASE_PATH)

    with closing(sqlite3.connect(str(db_path))) as conn:
        conn.row_factory = sqlite3.Row
        with closing(conn.cursor()) as cursor:
            cursor.execute(
                """
                SELECT
                    id,
                    password_length,
                    zxcvbn_score,
                    entropy_bits,
                    breach_count,
                    crack_time,
                    checked_at
                FROM password_reports
                ORDER BY checked_at DESC
                LIMIT ?
                """,
                (limit,),
            )
            rows = cursor.fetchall()

    return [
        PasswordReportRow(
            **{
                "id": int(r["id"]),
                "password_length": int(r["password_length"]) if r["password_length"] is not None else 0,
                "zxcvbn_score": int(r["zxcvbn_score"]) if r["zxcvbn_score"] is not None else 0,
                "entropy_bits": float(r["entropy_bits"]) if r["entropy_bits"] is not None else 0.0,
                "breach_count": int(r["breach_count"]) if r["breach_count"] is not None else 0,
                "crack_time": str(r["crack_time"]) if r["crack_time"] is not None else "",
                "checked_at": str(r["checked_at"]) if r["checked_at"] is not None else "",
            }
        )
        for r in rows
    ]


def clear_history() -> None:
    """Delete all report history rows."""

    initialize_database()

    db_path = Path(DATABASE_PATH)

    with closing(sqlite3.connect(str(db_path))) as conn:
        with closing(conn.cursor()) as cursor:
            cursor.execute("DELETE FROM password_reports")
        conn.commit()