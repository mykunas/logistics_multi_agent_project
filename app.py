from __future__ import annotations

from io import StringIO
from pathlib import Path

import pandas as pd
import streamlit as st

from src.workflow import LogisticsMultiAgentWorkflow


st.set_page_config(page_title="物流多 Agent 分析系统", page_icon="📦", layout="wide")

st.title("📦 物流运营数据分析多 Agent 工作流")
st.caption("数据整理 Agent → 异常识别 Agent → 策略分析 Agent → 报告生成 Agent")

with st.sidebar:
    st.header("使用说明")
    st.write("上传物流订单 CSV，系统会自动进行数据清洗、异常识别、策略建议和报告生成。")
    use_sample = st.checkbox("使用内置样例数据", value=True)
    uploaded_file = st.file_uploader("上传 CSV 文件", type=["csv"])

sample_path = Path("sample_data/orders_sample.csv")

try:
    if use_sample or uploaded_file is None:
        df = pd.read_csv(sample_path)
    else:
        df = pd.read_csv(uploaded_file)

    st.subheader("原始数据预览")
    st.dataframe(df.head(20), use_container_width=True)

    if st.button("运行多 Agent 分析", type="primary"):
        workflow = LogisticsMultiAgentWorkflow()
        result = workflow.run(df, save_report=False)

        st.success("多 Agent 工作流执行完成")

        m = result["metrics"]
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("总订单数", m["total_orders"])
        col2.metric("延误率", f"{m['delay_rate']}%")
        col3.metric("异常率", f"{m['abnormal_rate']}%")
        col4.metric("平均评分", m["avg_rating"])

        st.subheader("Agent 执行摘要")
        for item in result["agent_summaries"]:
            st.write("- " + item)

        st.subheader("主要风险")
        for item in result["risk_items"]:
            st.warning(item)

        st.subheader("重点片区分析")
        st.dataframe(result["station_analysis"].round(2), use_container_width=True)

        st.subheader("优化建议")
        for index, item in enumerate(result["strategies"], start=1):
            with st.expander(f"建议 {index}：{item['problem']}", expanded=True):
                st.write(f"**可能原因：** {item['cause']}")
                st.write(f"**执行动作：** {item['action']}")
                st.write(f"**预期效果：** {item['expected_effect']}")

        st.subheader("自动生成报告")
        st.markdown(result["report"])

        st.download_button(
            label="下载 Markdown 报告",
            data=result["report"].encode("utf-8"),
            file_name="logistics_multi_agent_report.md",
            mime="text/markdown",
        )
except Exception as exc:
    st.error(f"运行失败：{exc}")
