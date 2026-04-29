from __future__ import annotations

from pathlib import Path

from src.workflow import run_from_csv


if __name__ == "__main__":
    csv_path = Path("sample_data/orders_sample.csv")
    result = run_from_csv(csv_path, save_report=True)

    print("多 Agent 工作流执行完成")
    print("=" * 50)
    print("核心指标：")
    for key, value in result["metrics"].items():
        print(f"- {key}: {value}")

    print("\n风险提示：")
    for item in result["risk_items"]:
        print(f"- {item}")

    print("\n优化建议：")
    for index, item in enumerate(result["strategies"], start=1):
        print(f"{index}. {item['problem']}：{item['action']}")

    print(f"\n报告已生成：{result['report_path']}")
