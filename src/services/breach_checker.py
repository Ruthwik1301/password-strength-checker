"""Breach checking via Have I Been Pwned (HIBP) k-anonymity API.

Security requirements:
- Never send the full password.
- Send only the first 5 characters of the SHA1 hash.
"""

from __future__ import annotations

import hashlib
from typing import Dict, Optional

import requests


HIBP_RANGE_URL: str = "https://api.pwnedpasswords.com/range/{prefix}"


def check_breach(password: str, *, timeout_seconds: float = 10.0) -> int:
    """Check breach count for a password using HIBP k-anonymity.

    Args:
        password: Password candidate (never sent as-is).
        timeout_seconds: HTTP request timeout.

    Returns:
        Breach count (0 on failure/timeout/rate limiting).
    """

    if not password:
        return 0

    sha1 = hashlib.sha1(password.encode("utf-8")).hexdigest().upper()
    prefix = sha1[:5]
    suffix = sha1[5:]

    url = HIBP_RANGE_URL.format(prefix=prefix)

    try:
        resp = requests.get(url, timeout=timeout_seconds)
    except requests.exceptions.Timeout:
        return 0
    except requests.exceptions.RequestException:
        return 0

    # Rate limiting or other non-successful responses => treat as no data.
    if resp.status_code in {429}:
        return 0
    if resp.status_code < 200 or resp.status_code >= 300:
        return 0

    # Body format: "HASH_SUFFIX:COUNT" per line.
    # Example line: "1A2B3C4D5E:42"
    breach_count = 0
    try:
        for line in resp.text.splitlines():
            line = line.strip()
            if not line:
                continue
            parts = line.split(":")
            if len(parts) != 2:
                continue
            found_suffix, count_str = parts
            if found_suffix.upper() == suffix:
                breach_count = int(count_str)
                break
    except (ValueError, OSError):
        return 0

    return breach_count

