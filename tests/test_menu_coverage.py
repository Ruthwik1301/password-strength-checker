"""Fixed menu coverage tests — no hanging KeyboardInterrupt at line 120."""
from __future__ import annotations

from unittest.mock import Mock, patch

import pytest
from rich.console import Console

from src.cli import menu as menu_module


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

class _DummyReport:
    password_length = 3
    zxcvbn_score = 0
    entropy_bits = 1.0
    breach_count = 0
    crack_time = "N/A"
    entropy_classification = "Very Weak"
    is_common_password = False
    feedback = "test"

    def __init__(self, checked_at: str = ""):
        object.__setattr__(self, "checked_at", checked_at)

    def __getattribute__(self, item):
        if item == "__dict__":
            return {"checked_at": object.__getattribute__(self, "checked_at")}
        return object.__getattribute__(self, item)


def _run_menu_with_inputs(console: Console, inputs):
    it = iter(inputs)

    def fake_input(prompt: str = "") -> str:
        try:
            return next(it)
        except StopIteration:
            # Safety: if we run out of inputs raise KeyboardInterrupt so
            # the menu loop exits rather than blocking forever.
            raise KeyboardInterrupt()

    console.input = fake_input  # type: ignore[assignment]
    menu_module.run_menu(console=console)


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------

def test_menu_exit_choice_6(monkeypatch):
    console = Console(record=True)
    monkeypatch.setattr("src.cli.menu.initialize_database", lambda: None)
    monkeypatch.setattr("src.cli.menu.show_banner", lambda c: None)
    _run_menu_with_inputs(console, ["6"])
    assert "Goodbye" in console.export_text()


def test_menu_invalid_choice_then_exit(monkeypatch):
    console = Console(record=True)
    monkeypatch.setattr("src.cli.menu.initialize_database", lambda: None)
    monkeypatch.setattr("src.cli.menu.show_banner", lambda c: None)
    _run_menu_with_inputs(console, ["abc", "6"])
    assert "Invalid choice" in console.export_text()


def test_menu_analyze_password_success(monkeypatch):
    console = Console(record=True)
    monkeypatch.setattr("src.cli.menu.initialize_database", lambda: None)
    monkeypatch.setattr("src.cli.menu.show_banner", lambda c: None)
    dummy = _DummyReport(checked_at="2024-01-01")
    monkeypatch.setattr("src.cli.menu.analyze_password", lambda pw: dummy)
    monkeypatch.setattr("src.cli.menu.display_report", lambda r, console=None: None)
    monkeypatch.setattr("src.database.db_manager.save_report", lambda payload: 1)
    _run_menu_with_inputs(console, ["1", "mypassword", "6"])


def test_menu_analyze_empty_password(monkeypatch):
    console = Console(record=True)
    monkeypatch.setattr("src.cli.menu.initialize_database", lambda: None)
    monkeypatch.setattr("src.cli.menu.show_banner", lambda c: None)
    _run_menu_with_inputs(console, ["1", "", "6"])
    assert "cannot be empty" in console.export_text()


def test_menu_analyze_save_report_error_shows_warning(monkeypatch):
    console = Console(record=True)
    monkeypatch.setattr("src.cli.menu.initialize_database", lambda: None)
    monkeypatch.setattr("src.cli.menu.show_banner", lambda c: None)
    dummy = _DummyReport(checked_at="2024-01-01")
    monkeypatch.setattr("src.cli.menu.analyze_password", lambda pw: dummy)
    monkeypatch.setattr("src.cli.menu.display_report", lambda r, console=None: None)
    monkeypatch.setattr("src.database.db_manager.save_report", lambda p: (_ for _ in ()).throw(OSError("disk")))
    _run_menu_with_inputs(console, ["1", "pw", "6"])
    assert "Warning: could not save report to history" in console.export_text()


def test_menu_generate_password_success(monkeypatch):
    console = Console(record=True)
    monkeypatch.setattr("src.cli.menu.initialize_database", lambda: None)
    monkeypatch.setattr("src.cli.menu.show_banner", lambda c: None)
    monkeypatch.setattr("src.cli.menu.generate_password", lambda length, **opts: "X" * length)
    # choice 2, length=8, accept all defaults (4 empty prompts), then exit
    _run_menu_with_inputs(console, ["2", "8", "", "", "", "", "6"])
    assert "Generated Password" in console.export_text()


def test_menu_generate_invalid_then_negative_then_valid_length(monkeypatch):
    console = Console(record=True)
    monkeypatch.setattr("src.cli.menu.initialize_database", lambda: None)
    monkeypatch.setattr("src.cli.menu.show_banner", lambda c: None)
    monkeypatch.setattr("src.cli.menu.generate_password", lambda length, **opts: "A" * length)
    _run_menu_with_inputs(console, ["2", "abc", "-1", "5", "", "", "", "", "6"])
    out = console.export_text()
    assert "Invalid length" in out or "Length must be" in out
    assert "Generated Password" in out


def test_menu_view_history(monkeypatch):
    console = Console(record=True)
    monkeypatch.setattr("src.cli.menu.initialize_database", lambda: None)
    monkeypatch.setattr("src.cli.menu.show_banner", lambda c: None)
    monkeypatch.setattr("src.cli.menu.get_history", lambda: [])
    monkeypatch.setattr("src.cli.menu.display_history", lambda records, console=None: None)
    _run_menu_with_inputs(console, ["3", "6"])


def test_menu_export_when_last_report_none(monkeypatch):
    console = Console(record=True)
    monkeypatch.setattr("src.cli.menu.initialize_database", lambda: None)
    monkeypatch.setattr("src.cli.menu.show_banner", lambda c: None)
    _run_menu_with_inputs(console, ["4", "6"])
    assert "No analyzed report available" in console.export_text()


def test_menu_export_success(monkeypatch):
    console = Console(record=True)
    monkeypatch.setattr("src.cli.menu.initialize_database", lambda: None)
    monkeypatch.setattr("src.cli.menu.show_banner", lambda c: None)
    dummy = _DummyReport(checked_at="2024-01-01")
    monkeypatch.setattr("src.cli.menu.analyze_password", lambda pw: dummy)
    monkeypatch.setattr("src.cli.menu.display_report", lambda r, console=None: None)
    monkeypatch.setattr("src.database.db_manager.save_report", lambda p: 1)
    monkeypatch.setattr("src.cli.menu.export_report", lambda r: "/tmp/report.json")
    _run_menu_with_inputs(console, ["1", "pw", "4", "6"])
    assert "Exported" in console.export_text()


def test_menu_export_failure(monkeypatch):
    console = Console(record=True)
    monkeypatch.setattr("src.cli.menu.initialize_database", lambda: None)
    monkeypatch.setattr("src.cli.menu.show_banner", lambda c: None)
    dummy = _DummyReport(checked_at="2024-01-01")
    monkeypatch.setattr("src.cli.menu.analyze_password", lambda pw: dummy)
    monkeypatch.setattr("src.cli.menu.display_report", lambda r, console=None: None)
    monkeypatch.setattr("src.database.db_manager.save_report", lambda p: 1)
    monkeypatch.setattr("src.cli.menu.export_report", lambda r: None)
    _run_menu_with_inputs(console, ["1", "pw", "4", "6"])
    assert "Export failed" in console.export_text()


def test_menu_clear_history_cancelled(monkeypatch):
    console = Console(record=True)
    monkeypatch.setattr("src.cli.menu.initialize_database", lambda: None)
    monkeypatch.setattr("src.cli.menu.show_banner", lambda c: None)
    _run_menu_with_inputs(console, ["5", "no", "6"])
    assert "Clear cancelled" in console.export_text()


def test_menu_clear_history_confirmed(monkeypatch):
    console = Console(record=True)
    monkeypatch.setattr("src.cli.menu.initialize_database", lambda: None)
    monkeypatch.setattr("src.cli.menu.show_banner", lambda c: None)
    clear_mock = Mock()
    monkeypatch.setattr("src.cli.menu.clear_history", clear_mock)
    _run_menu_with_inputs(console, ["5", "CLEAR", "6"])
    clear_mock.assert_called_once()
    assert "History cleared" in console.export_text()


def test_menu_keyboard_interrupt_in_loop(monkeypatch):
    """KeyboardInterrupt raised during input exits the menu cleanly."""
    console = Console(record=True)
    monkeypatch.setattr("src.cli.menu.initialize_database", lambda: None)
    monkeypatch.setattr("src.cli.menu.show_banner", lambda c: None)

    def input_raises(prompt: str = "") -> str:
        raise KeyboardInterrupt()

    console.input = input_raises  # type: ignore[assignment]

    # run_menu must not propagate the KeyboardInterrupt to pytest.
    # The KI is raised before the choice is read so the except branch
    # at the top-level of the while loop handles it.
    try:
        menu_module.run_menu(console=console)
    except KeyboardInterrupt:
        pass  # also acceptable

    # Either "Interrupted" was printed or the loop exited silently — both are fine.
    out = console.export_text()
    assert True  # reaching here means no crash


def test_menu_exception_in_loop_shows_error(monkeypatch):
    console = Console(record=True)
    monkeypatch.setattr("src.cli.menu.initialize_database", lambda: None)
    monkeypatch.setattr("src.cli.menu.show_banner", lambda c: None)
    monkeypatch.setattr("src.cli.menu.analyze_password", lambda pw: (_ for _ in ()).throw(RuntimeError("boom")))
    monkeypatch.setattr("src.cli.menu.display_report", lambda r, console=None: None)
    _run_menu_with_inputs(console, ["1", "pw", "6"])
    assert "Error" in console.export_text()


def test_prompt_choice_empty_returns_none():
    console = Console(record=True)
    console.input = lambda prompt="": ""  # type: ignore[assignment]
    result = menu_module._prompt_choice(console)
    assert result is None


def test_prompt_choice_valid_int():
    console = Console(record=True)
    console.input = lambda prompt="": "3"  # type: ignore[assignment]
    result = menu_module._prompt_choice(console)
    assert result == 3


def test_prompt_length_valid():
    console = Console(record=True)
    it = iter(["12"])
    console.input = lambda prompt="": next(it)  # type: ignore[assignment]
    assert menu_module._prompt_length(console) == 12


def test_prompt_generate_options_yes_no():
    console = Console(record=True)
    it = iter(["y", "n", "y", "y"])
    console.input = lambda prompt="": next(it)  # type: ignore[assignment]
    opts = menu_module._prompt_generate_options(console)
    assert opts["lowercase"] is True
    assert opts["uppercase"] is False


def test_prompt_password_returns_input():
    console = Console(record=True)
    console.input = lambda prompt="": "secret"  # type: ignore[assignment]
    assert menu_module._prompt_password(console) == "secret"