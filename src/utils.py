from __future__ import annotations

from datetime import datetime
from pathlib import Path
from typing import Any, Dict

import pandas as pd


REQUIRED_COLUMNS = [
    "order_id",
    "station",
    "courier",
    "delivery_minutes",
    "promised_minutes",
    "status",
    "customer_rating",
    "distance_km",
    "package_type",
    "created_at",
]


def validate_columns(df: pd.DataFrame) -> None:
    missing = [col for col in REQUIRED_COLUMNS if col not in df.columns]
    if missing:
        raise ValueError(f"CSV 缺少必要字段：{', '.join(missing)}")


def safe_rate(part: float, total: float) -> float:
    if total == 0:
        return 0.0
    return round(part / total * 100, 2)


def ensure_output_dir(path: str | Path = "outputs") -> Path:
    output_dir = Path(path)
    output_dir.mkdir(parents=True, exist_ok=True)
    return output_dir


def save_markdown_report(content: str, output_dir: str | Path = "outputs") -> Path:
    output_dir = ensure_output_dir(output_dir)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    report_path = output_dir / f"logistics_agent_report_{timestamp}.md"
    report_path.write_text(content, encoding="utf-8")
    return report_path


def format_metric(value: Any, suffix: str = "") -> str:
    if isinstance(value, float):
        return f"{value:.2f}{suffix}"
    return f"{value}{suffix}"
