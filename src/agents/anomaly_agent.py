from __future__ import annotations

from typing import Any, Dict, List

import pandas as pd

from src.agents.base import AgentResult, BaseAgent
from src.config import WorkflowConfig
from src.utils import safe_rate


class AnomalyDetectionAgent(BaseAgent):
    """异常识别 Agent：定位延误、异常件、低评分和网点压力问题。"""

    name = "AnomalyDetectionAgent"

    def __init__(self, config: WorkflowConfig | None = None) -> None:
        self.config = config or WorkflowConfig()

    def run(self, context: Dict[str, Any]) -> AgentResult:
        df: pd.DataFrame = context["clean_df"].copy()
        logs: List[str] = []

        delayed_df = df[df["delay_minutes"] > self.config.delay_threshold_minutes]
        abnormal_df = df[df["is_abnormal"]]
        low_rating_df = df[df["customer_rating"] < self.config.low_rating_threshold]

        station_group = (
            df.groupby("station")
            .agg(
                order_count=("order_id", "count"),
                avg_delivery_minutes=("delivery_minutes", "mean"),
                delay_count=("is_delayed", "sum"),
                abnormal_count=("is_abnormal", "sum"),
                avg_rating=("customer_rating", "mean"),
            )
            .reset_index()
        )
        station_group["delay_rate"] = station_group.apply(
            lambda row: safe_rate(row["delay_count"], row["order_count"]), axis=1
        )
        station_group["abnormal_rate"] = station_group.apply(
            lambda row: safe_rate(row["abnormal_count"], row["order_count"]), axis=1
        )

        high_pressure_stations = station_group[
            (station_group["order_count"] >= self.config.high_pressure_order_count)
            | (station_group["delay_rate"] >= 20)
            | (station_group["avg_rating"] < self.config.low_rating_threshold)
        ].sort_values(by=["delay_rate", "abnormal_rate", "order_count"], ascending=False)

        courier_group = (
            df.groupby("courier")
            .agg(
                order_count=("order_id", "count"),
                avg_delivery_minutes=("delivery_minutes", "mean"),
                delay_count=("is_delayed", "sum"),
                avg_rating=("customer_rating", "mean"),
            )
            .reset_index()
        )
        courier_group["delay_rate"] = courier_group.apply(
            lambda row: safe_rate(row["delay_count"], row["order_count"]), axis=1
        )

        risk_items = []
        if len(delayed_df) > 0:
            risk_items.append(f"存在 {len(delayed_df)} 单明显延误，需关注路线规划和高峰期人力配置。")
        if len(abnormal_df) > 0:
            risk_items.append(f"存在 {len(abnormal_df)} 单异常件，需检查分拣、装车和交接环节。")
        if len(low_rating_df) > 0:
            risk_items.append(f"存在 {len(low_rating_df)} 单低评分订单，需跟进客户体验。")
        if len(high_pressure_stations) > 0:
            risk_items.append(f"识别出 {len(high_pressure_stations)} 个重点关注网点/片区。")

        if not risk_items:
            risk_items.append("整体运营状态较稳定，暂未发现明显高风险问题。")

        logs.append(self.log("完成延误、异常件、低评分和网点压力识别"))

        summary = " ".join(risk_items)

        return AgentResult(
            agent_name=self.name,
            summary=summary,
            data={
                "delayed_orders": delayed_df,
                "abnormal_orders": abnormal_df,
                "low_rating_orders": low_rating_df,
                "station_analysis": station_group.sort_values(by="delay_rate", ascending=False),
                "courier_analysis": courier_group.sort_values(by="delay_rate", ascending=False),
                "high_pressure_stations": high_pressure_stations,
                "risk_items": risk_items,
            },
            logs=logs,
        )
