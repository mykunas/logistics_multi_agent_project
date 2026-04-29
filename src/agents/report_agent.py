from __future__ import annotations

from datetime import datetime
from typing import Any, Dict, List

import pandas as pd

from src.agents.base import AgentResult, BaseAgent
from src.config import WorkflowConfig


class ReportAgent(BaseAgent):
    """报告生成 Agent：将多 Agent 的结果汇总成结构化 Markdown 报告。"""

    name = "ReportAgent"

    def __init__(self, config: WorkflowConfig | None = None) -> None:
        self.config = config or WorkflowConfig()

    def _table_from_records(self, records: List[Dict[str, Any]], columns: List[str]) -> str:
        if not records:
            return "暂无数据。"
        lines = []
        lines.append("| " + " | ".join(columns) + " |")
        lines.append("| " + " | ".join(["---"] * len(columns)) + " |")
        for item in records:
            row = [str(item.get(col, "")) for col in columns]
            lines.append("| " + " | ".join(row) + " |")
        return "\n".join(lines)

    def run(self, context: Dict[str, Any]) -> AgentResult:
        metrics: Dict[str, Any] = context["metrics"]
        strategies: List[Dict[str, str]] = context["strategies"]
        risk_items: List[str] = context["risk_items"]
        high_pressure_stations: pd.DataFrame = context["high_pressure_stations"]
        station_analysis: pd.DataFrame = context["station_analysis"]
        courier_analysis: pd.DataFrame = context["courier_analysis"]
        agent_summaries: List[str] = context.get("agent_summaries", [])

        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        station_records = station_analysis.head(5).round(2).to_dict(orient="records")
        courier_records = courier_analysis.head(5).round(2).to_dict(orient="records")
        pressure_records = high_pressure_stations.head(5).round(2).to_dict(orient="records")

        strategy_lines = []
        for index, item in enumerate(strategies, start=1):
            strategy_lines.append(
                f"### 建议 {index}：{item['problem']}\n\n"
                f"- 可能原因：{item['cause']}\n"
                f"- 执行动作：{item['action']}\n"
                f"- 预期效果：{item['expected_effect']}\n"
            )

        risk_lines = "\n".join([f"- {item}" for item in risk_items])
        summary_lines = "\n".join([f"- {item}" for item in agent_summaries])

        report = f"""# {self.config.report_title}

生成时间：{now}

## 一、项目说明

本项目采用多 Agent 协作方式完成物流运营数据分析。不同 Agent 分别负责数据整理、异常识别、策略分析和报告生成，避免单一模型或单一脚本处理复杂任务时出现指标遗漏、结论分散的问题。

## 二、多 Agent 协作流程

1. 数据整理 Agent：清洗订单数据，统一字段格式，生成基础指标；
2. 异常识别 Agent：识别延误、异常件、低评分和高压力片区；
3. 策略分析 Agent：根据异常类型生成可执行优化建议；
4. 报告生成 Agent：汇总结果，形成结构化运营报告。

## 三、核心运营指标

| 指标 | 数值 |
|---|---:|
| 总订单数 | {metrics['total_orders']} |
| 签收完成率 | {metrics['delivered_rate']}% |
| 平均配送耗时 | {metrics['avg_delivery_minutes']} 分钟 |
| 平均延误时长 | {metrics['avg_delay_minutes']} 分钟 |
| 延误率 | {metrics['delay_rate']}% |
| 异常率 | {metrics['abnormal_rate']}% |
| 平均客户评分 | {metrics['avg_rating']} |
| 涉及网点/片区数 | {metrics['station_count']} |
| 涉及快递员数 | {metrics['courier_count']} |

## 四、Agent 执行摘要

{summary_lines}

## 五、主要风险识别

{risk_lines}

## 六、重点片区分析 TOP 5

{self._table_from_records(station_records, ['station', 'order_count', 'avg_delivery_minutes', 'delay_count', 'delay_rate', 'abnormal_rate', 'avg_rating'])}

## 七、快递员维度分析 TOP 5

{self._table_from_records(courier_records, ['courier', 'order_count', 'avg_delivery_minutes', 'delay_count', 'delay_rate', 'avg_rating'])}

## 八、高压力片区

{self._table_from_records(pressure_records, ['station', 'order_count', 'avg_delivery_minutes', 'delay_rate', 'abnormal_rate', 'avg_rating'])}

## 九、优化建议

{chr(10).join(strategy_lines)}

## 十、结论

本次分析说明，多 Agent 协作适合用于物流运营类复杂任务。通过把数据处理、异常识别、策略生成和报告输出拆分给不同 Agent，可以让分析流程更清晰，也更容易扩展到真实业务系统中。后续可继续接入 Excel 自动读取、路线优化算法、大模型接口和 PDF/Word 自动报告导出功能。
"""

        return AgentResult(
            agent_name=self.name,
            summary="报告生成完成。",
            data={"report": report},
            logs=[self.log("完成 Markdown 报告生成")],
        )
