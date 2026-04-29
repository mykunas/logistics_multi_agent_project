from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List


@dataclass
class AgentResult:
    """统一的 Agent 返回结果。"""

    agent_name: str
    summary: str
    data: Dict[str, Any] = field(default_factory=dict)
    logs: List[str] = field(default_factory=list)


class BaseAgent:
    """所有 Agent 的基类。"""

    name: str = "BaseAgent"

    def log(self, message: str) -> str:
        return f"[{self.name}] {message}"

    def run(self, context: Dict[str, Any]) -> AgentResult:
        raise NotImplementedError("每个 Agent 都需要实现 run 方法")
