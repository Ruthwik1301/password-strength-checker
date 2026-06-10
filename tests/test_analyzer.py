from __future__ import annotations

from dataclasses import asdict

import pytest

from src.core.analyzer import analyze_password


def test_analyze_password_returns_report_fields(monkeypatch):
    # Patch dependencies to avoid network / heavy zxcvbn.
    monkeypatch.setattr(
        "src.core.analyzer.calculate_entropy",
        lambda pw: 50.0,
    )
    monkeypatch.setattr(
        "src.core.analyzer.classify_entropy",
        lambda e: "Moderate",
    )
    monkeypatch.setattr(
        "src.core.analyzer.is_common_password",
        lambda pw: False,
    )
    monkeypatch.setattr(
        "src.core.analyzer.check_breach",
        lambda pw: 3,
    )

    class DummyZ:
        def __init__(self):
            self._ = {
                "score": 2,
                "crack_times_display": {
                    "offline_slow_hashing_1e4_per_second": "1 hour",
                },
                "feedback": {
                    "warning": "Too guessable",
                    "suggestions": "add more chars",
                },
            }

        def get(self, k, default=None):
            return self._.get(k, default)

    monkeypatch.setattr(
        "src.core.analyzer.zxcvbn.zxcvbn",
        lambda pw: DummyZ().get("score"),
    )

    # The lambda above returns score only; instead patch zxcvbn.zxcvbn to return a dict-like.
    monkeypatch.setattr(
        "src.core.analyzer.zxcvbn.zxcvbn",
        lambda pw: {
            "score": 2,
            "crack_times_display": {
                "offline_slow_hashing_1e4_per_second": "1 hour",
            },
            "feedback": {"warning": "Too guessable"},
        },
    )

    report = analyze_password("Abcdef!123")

    assert report.password_length == len("Abcdef!123")
    assert report.zxcvbn_score == 2
    assert report.entropy_bits == 50.0
    assert report.entropy_classification == "Moderate"
    assert report.is_common_password is False
    assert report.breach_count == 3
    assert report.crack_time == "1 hour"
    assert isinstance(report.feedback, str)

    # Ensure raw password is not stored in report.
    assert "password" not in asdict(report)

