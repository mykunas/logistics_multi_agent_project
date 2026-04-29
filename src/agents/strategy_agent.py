from __future__ import annotations

from typing import Any, Dict, List

import pandas as pd

from src.agents.base import AgentResult, BaseAgent


class StrategyAgent(BaseAgent):
    """策略分析 Agent：根据异常识别结果生成可执行优化建议。"""

    name = "StrategyAgent"

    def run(self, context: Dict[str, Any]) -> AgentResult:
        metrics: Dict[str, Any] = context["metrics"]
        delayed_orders: pd.DataFrame = context["delayed_orders"]
        abnormal_orders: pd.DataFrame = context["abnormal_orders"]
        low_rating_orders: pd.DataFrame = context["low_rating_orders"]
        high_pressure_stations: pd.DataFrame = context["high_pressure_stations"]
        station_analysis: pd.DataFrame = context["station_analysis"]

        strategies: List[Dict[str, str]] = []
        logs: List[str] = []

        if metrics["delay_rate"] >= 15:
            strategies.append(
                {
                    "problem": "配送延误率偏高",
                    "cause": "可能与路线规划、派件批次安排、高峰期订单集中有关。",
                    "action": "按片区重新划分派件顺序，优先处理承诺时效较短订单；高峰期增加临时支援人员。",
                    "expected_effect": "预计可降低 5%-10% 的延误订单占比。",
                }
            )
        else:
            strategies.append(
                {
                    "problem": "配送时效整体可控",
                    "cause": "延误率未超过预警线，但仍存在局部延误。",
                    "action": "继续跟踪高延误订单，建立每日异常复盘机制。",
                    "expected_effect": "保持时效稳定，减少突发性延误。",
                }
            )

        if len(abnormal_orders) > 0:
            strategies.append(
                {
                    "problem": "异常件仍需重点关注",
                    "cause": "异常件通常来自分拣错误、装车漏扫、客户地址不清或交接不规范。",
                    "action": "建立异常件闭环台账，按错分、丢损、退回、延误分类追踪责任环节。",
                    "expected_effect": "提升异常件处理速度，降低客户投诉风险。",
                }
            )

        if metrics["avg_rating"] < 4.2 or len(low_rating_orders) > 0:
            strategies.append(
                {
                    "problem": "客户体验存在提升空间",
                    "cause": "低评分可能与配送沟通、送达时间、异常件解释不到位有关。",
                    "action": "对低评分订单进行回访，提炼常见问题；要求派件前规范电话或短信沟通。",
                    "expected_effect": "提升客户满意度，减少投诉和差评。",
                }
            )

        if len(high_pressure_stations) > 0:
            top_station = high_pressure_stations.iloc[0]
            strategies.append(
                {
                    "problem": f"{top_station['station']} 片区压力较高",
                    "cause": "该片区订单量、延误率或低评分指标较突出。",
                    "action": "对该片区进行人力复盘，必要时调整派件区域边界，并设置高峰期弹性支援。",
                    "expected_effect": "降低重点片区积压风险，提升派件稳定性。",
                }
            )

        if not strategies:
            strategies.append(
                {
                    "problem": "暂无明显运营风险",
                    "cause": "当前指标整体较稳定。",
                    "action": "保持日报监控，并继续积累历史数据用于趋势预测。",
                    "expected_effect": "提升运营管理的持续监控能力。",
                }
            )

        station_top3 = station_analysis.head(3).to_dict(orient="records")
        logs.append(self.log("完成策略建议生成"))

        summary = f"共生成 {len(strategies)} 条优化建议，覆盖时效、异常件、客户体验和重点片区管理。"

        return AgentResult(
            agent_name=self.name,
            summary=summary,
            data={"strategies": strategies, "station_top3": station_top3},
            logs=logs,
        )
