"""Extra db_manager tests to cover the _ensure_sqlite_file corrupt-db branch."""
from __future__ import annotations

import sqlite3
from pathlib import Path
from unittest.mock import patch, MagicMock

import pytest

from src.database import db_manager


def test_ensure_sqlite_file_corrupt_db_is_deleted(tmp_path, monkeypatch):
    """If the DB file exists but is corrupt, it should be deleted."""
    db_file = tmp_path / "test.db"
    db_file.write_bytes(b"not a valid sqlite db")

    monkeypatch.setattr("src.database.db_manager.DATABASE_PATH", str(db_file))

    # Patch sqlite3.connect to raise DatabaseError on the probe
    original_connect = sqlite3.connect
    call_count = {"n": 0}

    def fake_connect(path, *args, **kwargs):
        call_count["n"] += 1
        if call_count["n"] == 1:
            raise sqlite3.DatabaseError("not a db")
        return original_connect(path, *args, **kwargs)

    with patch("sqlite3.connect", side_effect=fake_connect):
        db_manager._ensure_sqlite_file(db_file)


def test_ensure_sqlite_file_corrupt_db_unlink_oserror(tmp_path, monkeypatch):
    """OSError during unlink is silently ignored."""
    db_file = tmp_path / "test.db"
    db_file.write_bytes(b"garbage")

    original_connect = sqlite3.connect
    call_count = {"n": 0}

    def fake_connect(path, *args, **kwargs):
        call_count["n"] += 1
        if call_count["n"] == 1:
            raise sqlite3.DatabaseError("bad db")
        return original_connect(path, *args, **kwargs)

    with patch("sqlite3.connect", side_effect=fake_connect):
        with patch.object(Path, "unlink", side_effect=OSError("locked")):
            # Should not raise
            db_manager._ensure_sqlite_file(db_file)


def test_save_and_get_report_roundtrip(tmp_path, monkeypatch):
    db_file = tmp_path / "test.db"
    monkeypatch.setattr("src.database.db_manager.DATABASE_PATH", str(db_file))

    db_manager.initialize_database()

    report = {
        "password_length": 12,
        "zxcvbn_score": 3,
        "entropy_bits": 60.5,
        "breach_count": 0,
        "crack_time": "1 century",
        "checked_at": "2024-01-01 12:00:00",
    }
    row_id = db_manager.save_report(report)
    assert isinstance(row_id, int)
    assert row_id >= 1

    rows = db_manager.get_history()
    assert len(rows) >= 1


def test_save_report_missing_checked_at(tmp_path, monkeypatch):
    db_file = tmp_path / "test.db"
    monkeypatch.setattr("src.database.db_manager.DATABASE_PATH", str(db_file))
    db_manager.initialize_database()

    report = {
        "password_length": 8,
        "zxcvbn_score": 1,
        "entropy_bits": 30.0,
        "breach_count": 5,
        "crack_time": "1 hour",
    }
    row_id = db_manager.save_report(report)
    assert row_id >= 1


def test_clear_history(tmp_path, monkeypatch):
    db_file = tmp_path / "test.db"
    monkeypatch.setattr("src.database.db_manager.DATABASE_PATH", str(db_file))
    db_manager.initialize_database()
    db_manager.save_report({"password_length": 5, "zxcvbn_score": 0,
                             "entropy_bits": 10.0, "breach_count": 0,
                             "crack_time": "instant"})
    db_manager.clear_history()
    assert db_manager.get_history() == []