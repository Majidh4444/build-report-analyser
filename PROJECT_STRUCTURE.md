# Project Structure

```
report-analyser/
│
├── app/
│   └── streamlit_app.py          ← v2: professional chatbot UI
│                                    Routes ALL requests through LangGraph agent
│
├── agent/
│   ├── __init__.py
│   ├── graph.py                  ← v2: agent_node + tool_node loop (ReAct pattern)
│   │                                Previously: only agent_node, no ToolNode
│   ├── nodes.py                  ← v2: agent_node uses llm.bind_tools() + messages
│   │                                Previously: used AgentExecutor black box
│   ├── state.py                  ← v2: added `messages` field for ToolNode
│   │                                Previously: no messages field
│   └── tools/
│       ├── __init__.py           ← Exports ALL_TOOLS
│       ├── excel_parser_tool.py  ← parse_report, get_test_summary
│       ├── comparison_tool.py    ← compare_smoke_reports, identify_regressions
│       ├── visualization_tool.py ← create_pass_fail_chart, create_trend_chart,
│       │                            create_pass_rate_gauge
│       └── report_generator_tool.py ← generate_pdf_report, generate_pptx_report
│
├── services/
│   ├── __init__.py
│   └── llm_service.py            ← ChatOpenAI via OpenRouter
│
├── outputs/                      ← Auto-created. Generated charts, PDFs, PPTX
│
├── temp_uploads/                 ← Auto-created. Uploaded Excel files
│
├── .env                          ← Local secrets (never commit)
├── .env.example                  ← Template for .env
├── requirements.txt              ← Python dependencies
│
├── README.md                     ← Setup, architecture overview, quick start
├── ARCHITECTURE.md               ← Deep-dive: graph flow, state, tool pattern
├── PROJECT_STRUCTURE.md          ← This file
└── USER_GUIDE.md                 ← End-user: how to use the chatbot
```

## Key files changed in v2

| File | Change |
|---|---|
| `agent/graph.py` | Added `ToolNode`; changed routing to `agent_node ↔ tool_node` loop |
| `agent/nodes.py` | Removed `AgentExecutor`; uses `llm.bind_tools()` + plain invoke |
| `agent/state.py` | Added `messages: Annotated[list[BaseMessage], operator.add]` |
| `app/streamlit_app.py` | Full rewrite: chatbot UI, routes through agent, dark theme |
| `README.md` | Updated with v2 architecture and chatbot instructions |
| `ARCHITECTURE.md` | Rewritten to explain agent_node + tool_node pattern |
| `USER_GUIDE.md` | Updated UI layout and example prompts |
