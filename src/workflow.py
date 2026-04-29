from __future__ import annotations

from pathlib import Path
from typing import Any, Dict

import pandas as pd

from src.agents.anomaly_agent import AnomalyDetectionAgent
from src.agents.data_cleaning_agent import DataCleaningAgent
from src.agents.report_agent import ReportAgent
from src.agents.strategy_agent import StrategyAgent
from src.config import WorkflowConfig
from src.utils import save_markdown_report


class LogisticsMultiAgentWorkflow:
    """多 Agent 工作流编排器。"""

    def __init__(self, config: WorkflowConfig | None = None) -> None:
        self.config = config or WorkflowConfig()
        self.data_cleaning_agent = DataCleaningAgent()
        self.anomaly_agent = AnomalyDetectionAgent(self.config)
        self.strategy_agent = StrategyAgent()
        self.report_agent = ReportAgent(self.config)

    def run(self, df: pd.DataFrame, save_report: bool = True) -> Dict[str, Any]:
        context: Dict[str, Any] = {"raw_df": df}
        agent_summaries = []
        all_logs = []

        cleaning_result = self.data_cleaning_agent.run(context)
        context.update(cleaning_result.data)
        agent_summaries.append(f"{cleaning_result.agent_name}：{cleaning_result.summary}")
        all_logs.extend(cleaning_result.logs)

        anomaly_result = self.anomaly_agent.run(context)
        context.update(anomaly_result.data)
        agent_summaries.append(f"{anomaly_result.agent_name}：{anomaly_result.summary}")
        all_logs.extend(anomaly_result.logs)

        strategy_result = self.strategy_agent.run(context)
        context.update(strategy_result.data)
        agent_summaries.append(f"{strategy_result.agent_name}：{strategy_result.summary}")
        all_logs.extend(strategy_result.logs)

        context["agent_summaries"] = agent_summaries
        report_result = self.report_agent.run(context)
        context.update(report_result.data)
        agent_summaries.append(f"{report_result.agent_name}：{report_result.summary}")
        all_logs.extend(report_result.logs)

        report_path: Path | None = None
        if save_report:
            report_path = save_markdown_report(context["report"])

        return {
            "metrics": context["metrics"],
            "risk_items": context["risk_items"],
            "strategies": context["strategies"],
            "station_analysis": context["station_analysis"],
            "courier_analysis": context["courier_analysis"],
            "high_pressure_stations": context["high_pressure_stations"],
            "report": context["report"],
            "report_path": str(report_path) if report_path else None,
            "agent_summaries": agent_summaries,
            "logs": all_logs,
        }


def run_from_csv(csv_path: str | Path, save_report: bool = True) -> Dict[str, Any]:
    df = pd.read_csv(csv_path)
    workflow = LogisticsMultiAgentWorkflow()
    return workflow.run(df, save_report=save_report)
