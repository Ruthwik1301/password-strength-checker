"""Password analysis orchestrator.

This module ties together:
- zxcvbn scoring
- entropy estimation
- blacklist checking
- breach checking

It returns a structured `PasswordReport`.

Security note:
- Never store or log the raw password.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Optional


import zxcvbn  # type: ignore

from .entropy import calculate_entropy, classify_entropy
from ..services.blacklist_service import is_common_password
from ..services.breach_checker import check_breach


@dataclass(frozen=True, slots=True)
class PasswordReport:
    """Structured password analysis result."""

    password_length: int
    zxcvbn_score: int
    entropy_bits: float
    entropy_classification: str
    is_common_password: bool
    breach_count: int
    crack_time: str
    feedback: str


def analyze_password(password: str) -> PasswordReport:
    """Analyze a password and return a `PasswordReport`.

    Args:
        password: Password candidate (not stored in the report).

    Returns:
        A `PasswordReport`.
    """

    # Never return or persist the raw password.
    password_length = len(password)

    # zxcvbn analysis
    z = zxcvbn.zxcvbn(password)
    z_score = int(z.get("score", 0))
    crack_time = str(
        z.get("crack_times_display", {}).get(
            "offline_slow_hashing_1e4_per_second", ""
        )
    )
    feedback = str(z.get("feedback", {}).get("warning", "")) or str(
        z.get("feedback", {}).get("suggestions", "")
    )

    entropy_bits = calculate_entropy(password)

    entropy_class = classify_entropy(entropy_bits)

    common = is_common_password(password)

    breach_count = check_breach(password)

    # Normalize feedback to a non-empty string.
    if not feedback:
        feedback = f"Entropy: {entropy_class}. Score: {z_score}."

    # Ensure crack_time exists.
    if crack_time == "":
        crack_time = "N/A"

    # checked_at is not part of the report dataclass; CLI/database may store timestamps separately.

    return PasswordReport(
        password_length=password_length,
        zxcvbn_score=z_score,
        entropy_bits=entropy_bits,
        entropy_classification=entropy_class,
        is_common_password=common,
        breach_count=breach_count,
        crack_time=crack_time,
        feedback=feedback,
    )

