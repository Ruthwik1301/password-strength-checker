from __future__ import annotations

from unittest.mock import Mock

import pytest

import src.main as main_module


def test_main_returns_0_on_keyboard_interrupt(monkeypatch):
    logger = Mock()
    monkeypatch.setattr(main_module, "get_logger", lambda name: logger)
    monkeypatch.setattr(main_module, "initialize_database", lambda: None)

    monkeypatch.setattr(main_module, "run_menu", lambda: (_ for _ in ()).throw(KeyboardInterrupt()))

    assert main_module.main() == 0
    # No exception logger call expected.
    logger.exception.assert_not_called()


def test_main_returns_1_on_unexpected_exception(monkeypatch):
    logger = Mock()
    monkeypatch.setattr(main_module, "get_logger", lambda name: logger)
    monkeypatch.setattr(main_module, "initialize_database", lambda: None)

    monkeypatch.setattr(main_module, "run_menu", lambda: (_ for _ in ()).throw(RuntimeError("boom")))

    assert main_module.main() == 1
    logger.exception.assert_called_once()


def test_main_logs_exception_when_database_init_fails(monkeypatch):
    logger = Mock()
    monkeypatch.setattr(main_module, "get_logger", lambda name: logger)
    monkeypatch.setattr(main_module, "initialize_database", lambda: (_ for _ in ()).throw(RuntimeError("db fail")))

    monkeypatch.setattr(main_module, "run_menu", lambda: None)

    assert main_module.main() == 0
    logger.exception.assert_called_once_with("Database initialization failed")

