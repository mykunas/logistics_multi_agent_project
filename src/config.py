from __future__ import annotations

from dataclasses import dataclass


@dataclass
class WorkflowConfig:
    """工作流配置。"""

    delay_threshold_minutes: int = 15
    low_rating_threshold: float = 3.5
    high_pressure_order_count: int = 20
    report_title: str = "物流运营数据分析多 Agent 工作流报告"
