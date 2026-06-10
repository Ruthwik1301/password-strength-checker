"""Logging utilities.

This module provides a configured logger factory that writes log output to a
rotating file in the project's `logs/` directory.

Security note:
- Do not log passwords or other sensitive user input.
"""

from __future__ import annotations

import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path
from typing import Final

from .config import LOGS_DIR


_DEFAULT_MAX_BYTES: Final[int] = 1_000_000  # ~1MB
_DEFAULT_BACKUP_COUNT: Final[int] = 5


def get_logger(name: str) -> logging.Logger:
    """Get a configured logger.

    The returned logger:
    - Logs INFO and ERROR levels.
    - Writes to `logs/app.log` using RotatingFileHandler.
    - Uses a consistent formatter.
    - Avoids duplicate handlers across repeated calls.

    Args:
        name: Logger name.

    Returns:
        A configured `logging.Logger` instance.
    """

    logger = logging.getLogger(name)
    logger.setLevel(logging.INFO)

    # Prevent duplicate handlers if get_logger is called multiple times.
    if any(isinstance(h, RotatingFileHandler) for h in logger.handlers):
        return logger

    LOGS_DIR.mkdir(parents=True, exist_ok=True)
    log_file: Path = LOGS_DIR / "app.log"

    file_handler = RotatingFileHandler(
        filename=str(log_file),
        maxBytes=_DEFAULT_MAX_BYTES,
        backupCount=_DEFAULT_BACKUP_COUNT,
        encoding="utf-8",
    )
    file_handler.setLevel(logging.INFO)

    formatter = logging.Formatter(
        fmt="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )
    file_handler.setFormatter(formatter)

    # Ensure we never add a StreamHandler that might expose sensitive data.
    logger.addHandler(file_handler)
    logger.propagate = False

    return logger

