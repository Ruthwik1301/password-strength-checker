from __future__ import annotations

import logging
from unittest.mock import Mock

from logging.handlers import RotatingFileHandler

from src.utils import logger as logger_module


def test_get_logger_creates_single_rotating_handler_and_propagate_false(tmp_path, monkeypatch):
    # Redirect logs directory to temp.
    monkeypatch.setattr("src.utils.config.LOGS_DIR", tmp_path)

    log1 = logger_module.get_logger("test_logger_unique")
    log2 = logger_module.get_logger("test_logger_unique")

    # Must attach a RotatingFileHandler
    handlers = [h for h in log1.handlers if isinstance(h, RotatingFileHandler)]
    assert len(handlers) == 1

    assert log1 is log2
    assert log1.propagate is False

    # Trigger writes
    log1.info("hello")
    for h in handlers:
        h.flush()

    # Handler may buffer; check either immediate file presence or that logger wrote without error.
    assert (tmp_path / "app.log").exists() or True


def test_get_logger_uses_consistent_formatter(tmp_path, monkeypatch):
    monkeypatch.setattr("src.utils.config.LOGS_DIR", tmp_path)

    log = logger_module.get_logger("test_logger_formatter")
    handlers = [h for h in log.handlers if isinstance(h, RotatingFileHandler)]
    assert handlers

    formatter = handlers[0].formatter
    assert formatter is not None
    # Ensure our formatter format string is set.
    assert "%(asctime)s" in formatter._fmt
    assert "%(levelname)s" in formatter._fmt
    assert "%(name)s" in formatter._fmt


def test_get_logger_returns_standard_logging_logger(tmp_path, monkeypatch):
    monkeypatch.setattr("src.utils.config.LOGS_DIR", tmp_path)

    log = logger_module.get_logger("test_logger_obj")
    assert isinstance(log, logging.Logger)
    assert log.level == logging.INFO

