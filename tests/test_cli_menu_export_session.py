from __future__ import annotations

from unittest.mock import Mock

import pytest
from rich.console import Console

from src.cli.menu import run_menu


def test_export_uses_last_report_in_memory(monkeypatch, tmp_path):
    # Prevent interactive get_history usage from being needed.
    monkeypatch.setattr(
        "src.cli.menu.initialize_database", lambda: None
    )
    monkeypatch.setattr(
        "src.cli.menu.get_history", lambda limit=50: []
    )
    monkeypatch.setattr(
        "src.cli.menu.clear_history", lambda: None
    )

    dummy_report = Mock()

    # Simulate analyze + export.
    monkeypatch.setattr(
        "src.cli.menu.analyze_password", lambda pw: dummy_report
    )
    monkeypatch.setattr(
        "src.cli.menu.display_report", lambda report, console=None: None
    )
    monkeypatch.setattr(
        "src.cli.menu.display_history", lambda records, console=None: None
    )

    # Ensure persistence doesn't need checked_at.
    monkeypatch.setattr(
        "src.cli.menu.save_report",
        lambda payload: 1,
        raising=False,
    )

    out_path = tmp_path / "report_1.json"
    monkeypatch.setattr(
        "src.cli.menu.export_report",
        lambda report: out_path,
    )

    # Simulate user inputs:
    # - choice 1 (analyze)
    # - password value
    # - choice 4 (export)
    # - choice 6 (exit)
    # run_menu prints banner each loop, so we need to stop after exit.
    inputs = iter(["1", "pw", "4", "6"])

    console = Console(record=True)

    def fake_input(prompt: str = "") -> str:
        return next(inputs)

    # Patch console.input
    monkeypatch.setattr(console, "input", fake_input)

    export_mock = Mock(return_value=out_path)
    monkeypatch.setattr(
        "src.cli.menu.export_report", export_mock
    )

    run_menu(console=console)

    export_mock.assert_called_once_with(dummy_report)


