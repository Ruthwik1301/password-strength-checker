"""Application entrypoint for the password strength checker."""

from __future__ import annotations


from typing import Final

from .database.db_manager import initialize_database
from .cli.menu import run_menu
from .utils.logger import get_logger


_APP_NAME: Final[str] = "password-strength-checker"


def main() -> int:
    """Run the application.

    Returns:
        Process exit code.
    """

    logger = get_logger(_APP_NAME)

    try:
        initialize_database()
    except Exception:
        # Don't crash hard; menu can still run, but persistence may fail.
        logger.exception("Database initialization failed")

    try:
        run_menu()
        return 0
    except KeyboardInterrupt:
        return 0
    except Exception:
        logger.exception("Unexpected error")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())

