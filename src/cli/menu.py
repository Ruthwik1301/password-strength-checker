"""Interactive CLI menu for the password strength checker.

This module implements the interactive loop and ties together the core/services
and Rich display helpers.

Security note:
- Do not log raw passwords.
"""

from __future__ import annotations

from typing import Any, Optional

from rich.console import Console

from .display import display_history, display_report, show_banner
from ..core.analyzer import analyze_password
from ..core.generator import generate_password
from ..database.db_manager import clear_history, get_history, initialize_database
from ..services.export_service import export_report


def _prompt_choice(console: Console) -> Optional[int]:
    """Prompt the user for a menu choice.

    Returns:
        Selected integer choice, or None if parsing fails.
    """

    console.print(
        "\n[bold yellow]Choose an option:[/bold yellow]\n"
        "  1) Analyze Password\n"
        "  2) Generate Password\n"
        "  3) View History\n"
        "  4) Export Last Report\n"
        "  5) Clear History\n"
        "  6) Exit\n"
    )

    raw = console.input("Enter choice (1-6): ").strip()
    if not raw:
        return None
    try:
        return int(raw)
    except ValueError:
        return None

    if raw and int(raw) < 1 or int(raw) > 6:
        return None
    return int(raw)


def _prompt_password(console: Console) -> str:
    """Prompt for a password candidate."""

    return console.input("Enter password to analyze: ")


def _prompt_length(console: Console) -> int:
    """Prompt for a password length with validation."""

    while True:
        raw = console.input("Enter generated password length (>= 1): ").strip()
        try:
            length = int(raw)
        except ValueError:
            console.print("[red]Invalid length. Enter an integer >= 1.[/red]")
            continue

        if length < 1:
            console.print("[red]Length must be >= 1.[/red]")
            continue

        return length


def _prompt_generate_options(console: Console) -> dict[str, bool]:
    """Prompt which character classes to include."""

    def yn(prompt: str, default: bool) -> bool:
        suffix = "Y/n" if default else "y/N"
        raw = console.input(f"{prompt} ({suffix}): ").strip().lower()
        if not raw:
            return default
        return raw in {"y", "yes", "1", "true", "t"}

    return {
        "lowercase": yn("Include lowercase?", True),
        "uppercase": yn("Include uppercase?", True),
        "digits": yn("Include digits?", True),
        "symbols": yn("Include symbols?", False),
    }


def run_menu(*, console: Optional[Console] = None) -> None:
    """Run the interactive CLI menu loop."""

    console = console or Console()
    initialize_database()

    # Kept in memory so we can export without reconstructing from DB.
    # Raw passwords are never stored or logged.
    last_report: Any | None = None

    while True:
        show_banner(console)
        choice = _prompt_choice(console)
        if choice is None:
            console.print("[red]Invalid choice. Please enter a number 1-6.[/red]")
            continue

        try:
            if choice == 1:
                password = _prompt_password(console)
                if not password:
                    console.print("[red]Password cannot be empty.[/red]")
                    continue

                report = analyze_password(password)
                last_report = report
                display_report(report, console=console)

                # Persist report metadata.
                try:
                    from ..database.db_manager import save_report

                    payload = {
                        "password_length": report.password_length,
                        "zxcvbn_score": report.zxcvbn_score,
                        "entropy_bits": report.entropy_bits,
                        "breach_count": report.breach_count,
                        "crack_time": report.crack_time,
                        "checked_at": report.__dict__.get("checked_at"),
                    }
                    save_report(payload)
                except Exception:
                    console.print("[yellow]Warning: could not save report to history.[/yellow]")

            elif choice == 2:
                length = _prompt_length(console)
                options = _prompt_generate_options(console)
                generated = generate_password(length, **options)
                console.print(f"\n[bold green]Generated Password:[/bold green] {generated}")

            elif choice == 3:
                records = get_history()
                display_history(records, console=console)

            elif choice == 4:
                if last_report is None:
                    console.print(
                        "[yellow]No analyzed report available to export in this session.[/yellow]"
                    )
                    continue

                out_path = export_report(last_report)
                if out_path is None:
                    console.print("[red]Export failed (I/O error).[/red]")
                else:
                    console.print(f"[bold cyan]Exported:[/bold cyan] {out_path}")

            elif choice == 5:
                confirm = console.input("Type 'CLEAR' to delete all history: ").strip().upper()
                if confirm != "CLEAR":
                    console.print("[yellow]Clear cancelled.[/yellow]")
                    continue
                clear_history()
                console.print("[bold green]History cleared.[/bold green]")

            elif choice == 6:
                console.print("[bold]Goodbye.[/bold]")
                break

        except KeyboardInterrupt:
            console.print("\n[bold]Interrupted. Exiting.[/bold]")
            break
        except Exception as e:
            console.print(f"[red]Error:[/red] {e}")


__all__ = ["run_menu"]

