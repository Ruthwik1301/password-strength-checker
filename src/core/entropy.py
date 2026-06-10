"""Password entropy calculation.

Implements a modern, practical entropy estimation based on the size of the
character set used by the password.

Security note:
- Do not log raw passwords.
"""

from __future__ import annotations

import math
from string import ascii_lowercase, ascii_uppercase, digits, punctuation
from typing import Final


_ALLOWED_PUNCTUATION: Final[str] = punctuation


def _has_any_chars(password: str, charset: str) -> bool:
    return any(ch in charset for ch in password)


def calculate_entropy(password: str) -> float:
    """Calculate password entropy in bits.

    This uses the common approximation:
        entropy = log2(charset_size) * password_length

    Where charset_size is inferred from which character classes are present.

    Args:
        password: Password candidate.

    Returns:
        Estimated entropy in bits. Returns 0.0 for empty passwords.
    """

    if not password:
        return 0.0

    charset_size = 0
    if _has_any_chars(password, ascii_lowercase):
        charset_size += len(ascii_lowercase)
    if _has_any_chars(password, ascii_uppercase):
        charset_size += len(ascii_uppercase)
    if _has_any_chars(password, digits):
        charset_size += len(digits)
    if _has_any_chars(password, _ALLOWED_PUNCTUATION):
        # punctuation contains printable ASCII punctuation characters.
        charset_size += len(_ALLOWED_PUNCTUATION)

    # Fallback: if we couldn't identify a charset (e.g., non-ascii), estimate
    # charset from unique characters.
    if charset_size <= 0:
        charset_size = len(set(password))

    if charset_size <= 1:
        return 0.0

    entropy = math.log2(charset_size) * len(password)
    return float(entropy)


def classify_entropy(entropy: float) -> str:
    """Classify entropy into qualitative buckets.

    Args:
        entropy: Entropy value in bits.

    Returns:
        One of: Very Weak, Weak, Moderate, Strong, Very Strong.

    Thresholds (bits):
        - < 20: Very Weak
        - < 40: Weak
        - < 60: Moderate
        - < 80: Strong
        - >= 80: Very Strong
    """

    if entropy < 20:
        return "Very Weak"
    if entropy < 40:
        return "Weak"
    if entropy < 60:
        return "Moderate"
    if entropy < 80:
        return "Strong"
    return "Very Strong"

