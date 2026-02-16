# 📊 Report Analyser

<div align="center">

![Python](https://img.shields.io/badge/Python-3.10+-blue?logo=python&logoColor=white)
![LangGraph](https://img.shields.io/badge/LangGraph-0.0.20-green)
![Streamlit](https://img.shields.io/badge/Streamlit-1.30-red?logo=streamlit&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-yellow)

**AI agent for comparative report analysis — regression detection, charts, PDF & PowerPoint exports.**  
Upload two build reports, chat with the agent, and get instant comparison charts, regression analysis, and executive documents.

[Features](#-features) · [Architecture](#-architecture) · [Quick Start](#-quick-start) · [Usage](#-usage) · [Tools](#-available-tools)

</div>

---

## ✨ Features

| Capability | Description |
|---|---|
| 📂 **Report Parsing** | Parses structured Excel reports automatically |
| 🔍 **Regression Detection** | Identifies tests that regressed between two builds |
| 📊 **Visualisations** | Pass/fail pie charts, trend bars, pass-rate gauges |
| 📄 **PDF Reports** | Executive summary with failure tables and embedded charts |
| 📑 **PowerPoint** | Leadership-ready `.pptx` presentation |
| 💬 **Chatbot UI** | Multi-turn conversation — ask follow-up questions freely |

---

## 🏗️ Architecture

```
Streamlit UI (chatbot)
        │
        │  graph.invoke(state)
        ▼
┌──────────────────────────────────────┐
│          LangGraph Graph             │
│                                      │
│  START ──► agent_node ──────────► END│
│               ▲     └──► tool_node  │
│               └──────────────────┘  │
│              (loops until done)      │
└──────────────────────────────────────┘
        │
        ▼
  Charts (.png) · PDF · PowerPoint (.pptx)
```

### Key Design: Two-Node ReAct Loop

| Node | Role |
|---|---|
| `agent_node` | LLM reasoning step — reads messages, decides which tool to call next |
| `tool_node` | Executes the tool and appends result back into state |

Every tool call is **visible**, **traceable**, and **interruptible** — no black-box execution.

### Project Structure

```
report-analyser/
├── app/
│   └── streamlit_app.py              # Chatbot UI
├── agent/
│   ├── graph.py                      # LangGraph state machine
│   ├── nodes.py                      # Agent node (LLM reasoning)
│   ├── state.py                      # State schema
│   └── tools/
│       ├── excel_parser_tool.py      # Parse reports, get summaries
│       ├── comparison_tool.py        # Compare reports, find regressions
│       ├── visualization_tool.py     # Charts and gauges
│       ├── report_generator_tool.py  # PDF + PowerPoint generation
│       └── __init__.py
├── services/
│   └── llm_service.py                # LLM client via OpenRouter
├── outputs/                          # ← Generated files (git-ignored)
├── temp_uploads/                     # ← Uploaded files (git-ignored)
├── .env.example                      # ← Copy to .env and fill in keys
├── requirements.txt
├── README.md
├── ARCHITECTURE.md
└── USER_GUIDE.md
```

---

## 🚀 Quick Start

### 1. Clone & Install

```bash
git clone https://github.com/YOUR_USERNAME/report-analyser.git
cd report-analyser
pip install -r requirements.txt
```

### 2. Configure Environment

```bash
cp .env.example .env
```

Edit `.env`:

```env
OPENROUTER_API_KEY=your_key_here
MODEL_NAME=anthropic/claude-3.5-sonnet
TEMPERATURE=0.1
```

**Get an OpenRouter API key:** [openrouter.ai](https://openrouter.ai) → Keys → Create New Key

### 3. Run

```bash
streamlit run app/streamlit_app.py
```

Open [http://localhost:8501](http://localhost:8501)

---

## 💡 Usage

1. **Upload** Report 1 (previous build) and Report 2 (current build) in the sidebar
2. **Use Quick Actions** or type freely:

```
"Compare both reports and highlight what regressed"
"Generate a full PDF report with all failure details"
"Create a PowerPoint for the leadership meeting"
"Which areas have the most failures?"
"Show me only the charts"
```

3. **Download** generated PDFs and PowerPoints directly from the sidebar

---

## 🔧 Available Tools

| Tool | Description |
|---|---|
| `parse_report` | Parses an Excel report; returns statistics and per-test failure details |
| `get_test_summary` | Human-readable summary of a parsed report |
| `compare_reports` | Delta analysis between two parsed reports |
| `identify_regressions` | Highlights tests that regressed between two builds |
| `create_pass_fail_chart` | Pie-chart comparing pass/fail counts across two reports |
| `create_trend_chart` | Bar-chart showing count changes between reports |
| `create_pass_rate_gauge` | Gauge chart showing pass rate for a single report |
| `generate_pdf_report` | Full PDF: executive summary, failure tables, charts |
| `generate_pptx_report` | PowerPoint presentation for leadership meetings |

---

## ⚙️ Environment Variables

| Variable | Default | Description |
|---|---|---|
| `OPENROUTER_API_KEY` | **required** | Your OpenRouter API key |
| `MODEL_NAME` | `anthropic/claude-3.5-sonnet` | LLM model via OpenRouter |
| `TEMPERATURE` | `0.1` | LLM temperature (lower = more focused) |

---

## 🔐 Security

> ⚠️ **Never commit** `.env`, `outputs/`, or `temp_uploads/` to version control.  
> All are covered by `.gitignore`.

---

## 📚 References

- [LangGraph Docs](https://langchain-ai.github.io/langgraph/)
- [LangChain Docs](https://python.langchain.com/)
- [OpenRouter Docs](https://openrouter.ai/docs)
- [python-pptx](https://python-pptx.readthedocs.io/)
- [ReportLab](https://www.reportlab.com/docs/reportlab-userguide.pdf)

---

## 📄 License

MIT License — free for personal, learning, and commercial use.

---

<div align="center">Built with ❤️ using LangGraph, LangChain, and Streamlit</div>
