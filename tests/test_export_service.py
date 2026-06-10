from __future__ import annotations

import json
from dataclasses import asdict
from pathlib import Path

import pytest

from src.core.analyzer import PasswordReport
from src.services.export_service import export_report


def test_export_report_creates_json(tmp_path, monkeypatch):
    # Monkeypatch REPORTS_DIR to a temp folder.
    from src import utils

    monkeypatch.setattr(
        "src.services.export_service.REPORTS_DIR",
        tmp_path,
    )

    report = PasswordReport(
        password_length=10,
        zxcvbn_score=3,
        entropy_bits=55.5,
        entropy_classification="Moderate",
        is_common_password=False,
        breach_count=0,
        crack_time="N/A",
        feedback="Looks okay",
    )

    out_path = export_report(report)
    assert out_path is not None
    assert out_path.exists()

    data = json.loads(out_path.read_text(encoding="utf-8"))
    assert data == asdict(report)

    assert out_path.name.startswith("report_")
    assert out_path.suffix == ".json"


def test_export_report_handles_os_error(monkeypatch, tmp_path):
    monkeypatch.setattr(
        "src.services.export_service.REPORTS_DIR",
        tmp_path,
    )

    report = PasswordReport(
        password_length=1,
        zxcvbn_score=0,
        entropy_bits=0.0,
        entropy_classification="Very Weak",
        is_common_password=False,
        breach_count=0,
        crack_time="N/A",
        feedback="",
    )

    # Force open to raise.
    def bad_open(*args, **kwargs):
        raise OSError("disk full")

    monkeypatch.setattr(Path, "open", bad_open)

    assert export_report(report) is None

