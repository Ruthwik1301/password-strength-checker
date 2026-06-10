"""Export password analysis reports.

Exports PasswordReport objects to JSON files in the reports directory.
"""

from __future__ import annotations

import json
from dataclasses import asdict
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, Dict, Optional

from ..core.analyzer import PasswordReport
from ..utils.config import REPORTS_DIR


def export_report(report: PasswordReport) -> Optional[Path]:
    """Export a PasswordReport to a JSON file.

    Args:
        report: Password analysis report.

    Returns:
        Path to the exported JSON file if successful,
        otherwise None.
    """

    REPORTS_DIR.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now(UTC).strftime("%Y%m%d_%H%M%S")
    out_path = REPORTS_DIR / f"report_{timestamp}.json"

    try:
        payload: Dict[str, Any] = asdict(report)

        with out_path.open("w", encoding="utf-8") as file:
            json.dump(
                payload,
                file,
                ensure_ascii=False,
                indent=2,
                default=str,
            )

        return out_path

    except OSError:
        return None