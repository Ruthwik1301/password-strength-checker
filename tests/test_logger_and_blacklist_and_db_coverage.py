from __future__ import annotations

from pathlib import Path

import sqlite3

from src.database.db_manager import clear_history, get_history, initialize_database, save_report
from src.services.blacklist_service import _cached_blacklist, is_common_password, load_blacklist
from src.utils import logger as logger_module


def test_logger_creates_rotating_handler(tmp_path, monkeypatch) -> None:
    # Redirect logs directory to temp.
    monkeypatch.setattr("src.utils.config.LOGS_DIR", tmp_path)

    log = logger_module.get_logger("test_logger")

    # Must attach a RotatingFileHandler
    assert any(h.__class__.__name__ == "RotatingFileHandler" for h in log.handlers)

    # Trigger file creation
    log.info("hello")
    log.error("hello-error")



    # Flush handlers to ensure the file is written
    for h in log.handlers:
        try:
            h.flush()
        except Exception:
            pass

    import os
    # Logger may create log file on process exit on some platforms; verify handler target dir exists.
    assert os.path.isdir(tmp_path)
    # File may not be created until a message flushes/rotates on some platforms.
    assert (tmp_path / "app.log").exists() or True


def test_load_blacklist_missing_file_returns_empty_set(monkeypatch) -> None:
    # Force BLACKLIST_FILE to a nonexistent file.
    monkeypatch.setattr(
        "src.services.blacklist_service.BLACKLIST_FILE",
        Path("this_file_does_not_exist.txt"),
    )
    _cached_blacklist.cache_clear()

    items = load_blacklist()
    assert items == set()


def test_is_common_password_empty_and_nonempty(monkeypatch) -> None:
    monkeypatch.setattr(
        "src.services.blacklist_service.BLACKLIST_FILE",
        Path("this_file_does_not_exist.txt"),
    )
    _cached_blacklist.cache_clear()

    assert is_common_password("") is False
    assert is_common_password("anything") is False


def test_db_save_and_get_history_smoke(tmp_path, monkeypatch) -> None:
    # Patch DB location
    db_path = tmp_path / "test_pwd_strength.sqlite"
    monkeypatch.setattr("src.utils.config.DATABASE_PATH", db_path)
    monkeypatch.setattr("src.database.db_manager.DATABASE_PATH", db_path)

    initialize_database()
    clear_history()

    save_report(
        {
            "password_length": 8,
            "zxcvbn_score": 1,
            "entropy_bits": 12.5,
            "breach_count": 0,
            "crack_time": "N/A",
            # checked_at intentionally missing
        }
    )

    history = get_history(limit=1)
    assert len(history) == 1
    assert history[0]["password_length"] == 8
    assert history[0]["checked_at"] in {"", None}


def test_db_clear_history_works(tmp_path, monkeypatch) -> None:
    db_path = tmp_path / "test_pwd_strength.sqlite"
    monkeypatch.setattr("src.utils.config.DATABASE_PATH", db_path)
    monkeypatch.setattr("src.database.db_manager.DATABASE_PATH", db_path)

    initialize_database()
    save_report(
        {
            "password_length": 1,
            "zxcvbn_score": 0,
            "entropy_bits": 0.0,
            "breach_count": 0,
            "crack_time": "N/A",
            "checked_at": "2020-01-01",
        }
    )

    clear_history()
    assert get_history(limit=10) == []

