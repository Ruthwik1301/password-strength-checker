from __future__ import annotations

import hashlib
from unittest.mock import Mock

import pytest

from src.services.breach_checker import check_breach


def _sha1_upper(s: str) -> str:
    return hashlib.sha1(s.encode("utf-8")).hexdigest().upper()


def test_check_breach_success_parses_count(monkeypatch):
    password = "password123"
    sha1 = _sha1_upper(password)
    prefix = sha1[:5]
    suffix = sha1[5:]

    mock_resp = Mock()
    mock_resp.status_code = 200

    # Include a line with the matching suffix.
    mock_resp.text = f"{suffix}:17\nAAAAA:1\n"

    def mock_get(url, timeout):
        assert prefix in url
        assert password not in url
        return mock_resp

    monkeypatch.setattr("src.services.breach_checker.requests.get", mock_get)

    assert check_breach(password, timeout_seconds=0.1) == 17


def test_check_breach_timeout_returns_zero(monkeypatch):
    def mock_get(url, timeout):
        raise Exception("timeout")

    monkeypatch.setattr("src.services.breach_checker.requests.get", mock_get)

    # Our implementation catches requests.exceptions.Timeout, not generic.
    # So patch to raise the correct exception type.
    import requests

    def mock_get_timeout(url, timeout):
        raise requests.exceptions.Timeout()

    monkeypatch.setattr("src.services.breach_checker.requests.get", mock_get_timeout)

    assert check_breach("abc", timeout_seconds=0.1) == 0


def test_check_breach_rate_limited_returns_zero(monkeypatch):
    mock_resp = Mock()
    mock_resp.status_code = 429
    mock_resp.text = ""

    def mock_get(url, timeout):
        return mock_resp

    monkeypatch.setattr("src.services.breach_checker.requests.get", mock_get)

    assert check_breach("abc", timeout_seconds=0.1) == 0


def test_check_breach_api_failure_returns_zero(monkeypatch):
    import requests

    def mock_get(url, timeout):
        raise requests.exceptions.RequestException()

    monkeypatch.setattr("src.services.breach_checker.requests.get", mock_get)

    assert check_breach("abc", timeout_seconds=0.1) == 0

