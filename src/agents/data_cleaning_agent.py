from __future__ import annotations

from typing import Any, Dict

import pandas as pd

from src.agents.base import AgentResult, BaseAgent
from src.utils import safe_rate, validate_columns


class DataCleaningAgent(BaseAgent):
    """数据整理 Agent：负责清洗订单数据，并生成基础运营指标。"""

    name = "DataCleaningAgent"

    def run(self, context: Dict[str, Any]) -> AgentResult:
        df: pd.DataFrame = context["raw_df"].copy()
        logs = []

        validate_columns(df)
        logs.append(self.log("字段校验通过"))

        before_rows = len(df)
        df = df.drop_duplicates(subset=["order_id"])
        after_rows = len(df)
        logs.append(self.log(f"去重完成：删除 {before_rows - after_rows} 条重复订单"))

        numeric_columns = ["delivery_minutes", "promised_minutes", "customer_rating", "distance_km"]
        for col in numeric_columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")

        df["created_at"] = pd.to_datetime(df["created_at"], errors="coerce")
        df["status"] = df["status"].fillna("unknown").astype(str).str.lower().str.strip()
        df["station"] = df["station"].fillna("未标记网点").astype(str).str.strip()
        df["courier"] = df["courier"].fillna("未标记人员").astype(str).str.strip()
        df["package_type"] = df["package_type"].fillna("normal").astype(str).str.lower().str.strip()

        df = df.dropna(subset=["delivery_minutes", "promised_minutes", "customer_rating", "distance_km"])
        logs.append(self.log("缺失值和异常格式处理完成"))

        df["is_delayed"] = df["delivery_minutes"] > df["promised_minutes"]
        df["delay_minutes"] = (df["delivery_minutes"] - df["promised_minutes"]).clip(lower=0)
        df["is_abnormal"] = df["status"].isin(["delayed", "lost", "damaged", "returned", "exception"])
        df["is_low_rating"] = df["customer_rating"] < 3.5

        total_orders = len(df)
        delivered_orders = int((df["status"] == "delivered").sum())
        delayed_orders = int(df["is_delayed"].sum())
        abnormal_orders = int(df["is_abnormal"].sum())

        metrics = {
            "total_orders": total_orders,
            "delivered_orders": delivered_orders,
            "avg_delivery_minutes": round(float(df["delivery_minutes"].mean()), 2),
            "avg_delay_minutes": round(float(df["delay_minutes"].mean()), 2),
            "avg_rating": round(float(df["customer_rating"].mean()), 2),
            "delay_rate": safe_rate(delayed_orders, total_orders),
            "abnormal_rate": safe_rate(abnormal_orders, total_orders),
            "delivered_rate": safe_rate(delivered_orders, total_orders),
            "station_count": int(df["station"].nunique()),
            "courier_count": int(df["courier"].nunique()),
        }

        summary = (
            f"完成 {total_orders} 条订单数据整理，平均配送耗时 {metrics['avg_delivery_minutes']} 分钟，"
            f"延误率 {metrics['delay_rate']}%，异常率 {metrics['abnormal_rate']}%。"
        )

        return AgentResult(
            agent_name=self.name,
            summary=summary,
            data={"clean_df": df, "metrics": metrics},
            logs=logs,
        )
