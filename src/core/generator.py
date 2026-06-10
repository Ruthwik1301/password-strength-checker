"""Cryptographically secure password generation."""

from __future__ import annotations

import secrets
import string
from typing import Final


_DEFAULT_MIN_LEN: Final[int] = 1


def generate_password(
    length: int,
    *,
    lowercase: bool = True,
    uppercase: bool = True,
    digits: bool = True,
    symbols: bool = False,
) -> str:
    """Generate a cryptographically secure password.

    Args:
        length: Desired password length (must be >= 1).
        lowercase: Include lowercase letters.
        uppercase: Include uppercase letters.
        digits: Include digits.
        symbols: Include symbols.

    Returns:
        A generated password.

    Raises:
        ValueError: If length is invalid or no character classes are selected.
    """

    if not isinstance(length, int) or length < _DEFAULT_MIN_LEN:
        raise ValueError("length must be an integer >= 1")

    alphabet = ""
    if lowercase:
        alphabet += string.ascii_lowercase
    if uppercase:
        alphabet += string.ascii_uppercase
    if digits:
        alphabet += string.digits
    if symbols:
        # Use printable punctuation (excluding whitespace).
        alphabet += string.punctuation

    if not alphabet:
        raise ValueError("At least one character class must be enabled")

    return "".join(secrets.choice(alphabet) for _ in range(length))

