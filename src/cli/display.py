"""CLI display helpers.

Provides Rich-based rendering utilities for banners, reports, and history.
No menu or input handling is implemented.

Security note:
- These functions must never log or persist raw passwords.
"""

from __future__ import annotations

from typing import Any, Sequence

from rich.console import Console
from rich.panel import Panel
from rich.table import Table


def show_banner(console: Console | None = None) -> None:
    """Display a cybersecurity-themed banner."""

    console = console or Console()

    panel = Panel.fit(
        "[bold cyan]PASSWORD STRENGTH CHECKER[/bold cyan]\n"
        "[dim]Entropy • Breach Intelligence • Zxcvbn scoring[/dim]",
        title="[bold]Secure Audit[/bold]",
        border_style="cyan",
    )
    console.print(panel)


def display_banner(console: Console | None = None) -> None:
    """Backward-compatible alias for :func:`show_banner`.

    Some tests import ``display_banner``.
    """

    show_banner(console)


def display_report(report: Any, *, console: Console | None = None) -> None:
    """Display a single password report.

    Args:
        report: Object (typically :class:`~src.core.analyzer.PasswordReport`)
            with expected attributes.
        console: Optional Rich console.
    """

    console = console or Console()

    table = Table(title="Analysis Result", box=None, show_header=False)
    table.add_row("Length", str(getattr(report, "password_length", "")))
    table.add_row("Zxcvbn Score", str(getattr(report, "zxcvbn_score", "")))
    table.add_row("Entropy (bits)", str(getattr(report, "entropy_bits", "")))
    table.add_row("Entropy Class", str(getattr(report, "entropy_classification", "")))
    table.add_row(
        "Common Password",
        "Yes" if getattr(report, "is_common_password", False) else "No",
    )
    table.add_row("HIBP Breach Count", str(getattr(report, "breach_count", "")))
    table.add_row("Estimated Crack Time", str(getattr(report, "crack_time", "")))
    table.add_row("Feedback", str(getattr(report, "feedback", "")))

    console.print(table)


def display_history(records: Sequence[Any] | None, *, console: Console | None = None) -> None:
    """Display report history.

    Args:
        records: Sequence of record-like objects/dicts.
        console: Optional Rich console.
    """

    console = console or Console()

    records = records or []
    if not records:
        console.print(Panel("No history available.", border_style="dim"))
        return

    table = Table(title="History", box=None)
    table.add_column("Checked At", style="cyan")
    table.add_column("Length", justify="right")
    table.add_column("Zxcvbn", justify="right")
    table.add_column("Entropy", justify="right")
    table.add_column("Breach", justify="right")

    for r in records:
        if isinstance(r, dict):
            checked_at = r.get("checked_at", "")
            length = r.get("password_length", "")
            zscore = r.get("zxcvbn_score", "")
            entropy = r.get("entropy_bits", "")
            breach = r.get("breach_count", "")
        else:
            checked_at = getattr(r, "checked_at", "")
            length = getattr(r, "password_length", "")
            zscore = getattr(r, "zxcvbn_score", "")
            entropy = getattr(r, "entropy_bits", "")
            breach = getattr(r, "breach_count", "")

        table.add_row(str(checked_at), str(length), str(zscore), str(entropy), str(breach))

    console.print(table)

