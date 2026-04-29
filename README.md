# 物流运营数据分析多 Agent 工作流

这是一个可直接运行的 Python 项目，用于演示“多 Agent 协作”在物流运营分析中的应用。项目围绕订单数据、派件时效、异常件、客户评分等指标，自动完成数据整理、异常识别、优化建议生成和报告输出。

## 项目亮点

- **数据整理 Agent**：清洗订单数据，统一字段格式，生成核心指标。
- **异常识别 Agent**：识别延误、异常件、低评分、高压力网点等问题。
- **策略分析 Agent**：根据异常类型生成运营优化建议。
- **报告生成 Agent**：自动输出 Markdown 分析报告。
- **可视化演示界面**：支持通过 Streamlit 上传 CSV 并一键分析。

## 适合填写到申请表的描述

我搭建了一个“物流运营数据分析多 Agent 工作流”，用于辅助完成物流场景中的数据整理、问题诊断、优化建议生成和报告输出。项目将复杂任务拆分为数据整理 Agent、异常识别 Agent、策略分析 Agent 和报告生成 Agent。各 Agent 分工协作，先对订单、时效、异常件、客户评分等数据进行清洗，再识别延误、异常件和网点压力问题，最后生成结构化优化建议和运营报告。相比单独使用一个 AI 模型，多 Agent 协作能减少指标遗漏，提高复杂任务处理稳定性。目前项目支持本地 CSV 数据分析和网页端演示，可用于物流运营分析、实习报告整理和论文数据分析等场景。

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 命令行运行示例

```bash
python run_demo.py
```

运行后会在 `outputs/` 目录生成报告文件。

### 3. 启动网页演示

```bash
streamlit run app.py
```

打开浏览器后，可以上传自己的 CSV 文件，也可以使用项目内置样例数据。

## CSV 字段说明

默认字段如下：

| 字段名 | 说明 |
|---|---|
| order_id | 订单编号 |
| station | 网点/片区 |
| courier | 快递员 |
| delivery_minutes | 配送耗时，单位分钟 |
| promised_minutes | 承诺时效，单位分钟 |
| status | 状态，如 delivered、delayed、lost、damaged |
| customer_rating | 客户评分，1-5 分 |
| distance_km | 配送距离，单位公里 |
| package_type | 包裹类型 |
| created_at | 下单时间 |

## 项目结构

```text
logistics_multi_agent_project/
├── app.py                         # Streamlit 网页演示
├── run_demo.py                    # 命令行演示入口
├── requirements.txt               # 依赖文件
├── sample_data/
│   └── orders_sample.csv          # 样例物流订单数据
├── outputs/                       # 报告输出目录
└── src/
    ├── workflow.py                # 多 Agent 编排器
    ├── config.py                  # 配置项
    ├── utils.py                   # 工具函数
    └── agents/
        ├── base.py                # Agent 基类
        ├── data_cleaning_agent.py # 数据整理 Agent
        ├── anomaly_agent.py       # 异常识别 Agent
        ├── strategy_agent.py      # 策略分析 Agent
        └── report_agent.py        # 报告生成 Agent
```

## 后续可扩展方向

1. 接入真实 WMS/TMS/快递系统导出的数据；
2. 接入 Claude、GPT、DeepSeek 等模型，让策略建议更自然；
3. 增加路线优化、人员排班和仓储压力预测模块；
4. 增加自动生成 Word/PDF 报告功能；
5. 部署到轻量服务器，作为个人在线作品展示。

## 注意

本项目默认使用规则引擎实现，不需要 API Key，方便直接运行和演示。如果需要接入真实大模型，可在 `src/strategy_agent.py` 或 `src/report_agent.py` 中扩展 LLM 调用逻辑。
