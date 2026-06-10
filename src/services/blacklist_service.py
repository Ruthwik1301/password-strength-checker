"""Blacklist service.

Loads a password blacklist from `data/common_passwords.txt` and provides an
efficient membership check.

This module never logs passwords.
"""

from __future__ import annotations

from functools import lru_cache
from typing import Optional, Set

from ..utils.config import BLACKLIST_FILE


def load_blacklist() -> Set[str]:
    """Load the blacklist from the configured text file.

    Returns:
        A set of blacklisted passwords (strings). Empty set if the file cannot
        be read.

    Notes:
        - Input lines are stripped.
        - Empty lines and comment lines (starting with '#') are ignored.
    """

    try:
        raw = BLACKLIST_FILE.read_text(encoding="utf-8")
    except FileNotFoundError:
        return set()
    except OSError:
        return set()

    items: Set[str] = set()
    for line in raw.splitlines():
        s = line.strip()
        if not s:
            continue
        if s.startswith("#"):
            continue
        items.add(s)

    return items


@lru_cache(maxsize=1)
def _cached_blacklist() -> Set[str]:
    return load_blacklist()


def is_common_password(password: str) -> bool:
    """Check whether a password is present in the blacklist.

    Args:
        password: Password candidate.

    Returns:
        True if the password exists in the blacklist, otherwise False.
    """

    if not password:
        return False
    # Efficient set lookup.
    return password in _cached_blacklist()

