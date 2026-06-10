"""Cover missing display.py lines."""
from __future__ import annotations

from rich.console import Console

from src.cli.display import display_history, display_report, show_banner, display_banner


class _FakeReport:
    password_length = 8
    zxcvbn_score = 3
    entropy_bits = 52.0
    entropy_classification = "Moderate"
    is_common_password = False
    breach_count = 0
    crack_time = "1 year"
    feedback = "Good"


def test_show_banner_no_console():
    show_banner()  # uses default Console()


def test_show_banner_with_console():
    console = Console(record=True)
    show_banner(console)
    assert "PASSWORD" in console.export_text()


def test_display_banner_alias():
    console = Console(record=True)
    display_banner(console)
    assert "PASSWORD" in console.export_text()


def test_display_report_basic():
    console = Console(record=True)
    display_report(_FakeReport(), console=console)
    out = console.export_text()
    assert "8" in out


def test_display_report_common_password_yes():
    class CommonReport(_FakeReport):
        is_common_password = True

    console = Console(record=True)
    display_report(CommonReport(), console=console)
    assert "Yes" in console.export_text()


def test_display_report_no_console():
    display_report(_FakeReport())  # uses default Console()


def test_display_history_empty():
    console = Console(record=True)
    display_history([], console=console)
    assert "No history" in console.export_text()


def test_display_history_none():
    console = Console(record=True)
    display_history(None, console=console)
    assert "No history" in console.export_text()


def test_display_history_with_dicts():
    console = Console(record=True)
    records = [
        {"checked_at": "2024-01-01", "password_length": 8, "zxcvbn_score": 3,
         "entropy_bits": 50.0, "breach_count": 0}
    ]
    display_history(records, console=console)
    assert "2024-01-01" in console.export_text()


def test_display_history_with_objects():
    class Row:
        checked_at = "2024-02-01"
        password_length = 10
        zxcvbn_score = 4
        entropy_bits = 60.0
        breach_count = 1

    console = Console(record=True)
    display_history([Row()], console=console)
    assert "2024-02-01" in console.export_text()


def test_display_history_no_console():
    display_history([])  # uses default Console()