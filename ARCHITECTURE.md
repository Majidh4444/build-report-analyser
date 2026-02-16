# Architecture Guide — Report Analyser

## Overview

The system is a LangGraph **ReAct agent** that autonomously decides which tools to call based on the user's natural-language request. The Streamlit chatbot is a thin layer that passes messages into the graph and displays results.

---

## Why agent_node + tool_node (not just AgentExecutor)?

### v1 problem

```python
# v1 — tools are hidden inside AgentExecutor
agent_executor = AgentExecutor(agent=agent, tools=ALL_TOOLS)
result = agent_executor.invoke({"input": user_input})
# LangGraph never sees individual tool calls
# State is not updated between tool executions
# Cannot interrupt, inspect, or branch mid-execution
```

### v2 solution

```
LangGraph Graph
─────────────────────────────────────────────
START
  │
  ▼
agent_node                         ← LLM decides next action
  │
  ├─► (tool_calls present?) ──YES──► tool_node   ← Executes the tool
  │                                      │
  │                                      │ ToolMessage appended to state
  │                                      ▼
  │                               agent_node     ← LLM reasons on result
  │
  └─► (no tool_calls) ──────────────► END
```

Each node is **transparent**:
- `agent_node` returns an `AIMessage` — visible in `state["messages"]`
- `tool_node` returns a `ToolMessage` — visible in `state["messages"]`
- Every step can be logged, tested, or interrupted

---

## Data Flow

```
User types message
      │
      ▼
streamlit_app.py::run_agent()
      │  builds state dict with:
      │    messages=[ ...history..., HumanMessage(user_text) ]
      │    report1_path, report2_path
      │
      ▼
graph.invoke(state)
      │
      ├─► agent_node
      │     llm_with_tools.invoke(messages)
      │     → AIMessage(content="...", tool_calls=[{name:"parse_report",...}])
      │
      ├─► tool_node
      │     executes parse_report(file_path=...)
      │     → ToolMessage(content={statistics:...})
      │
      ├─► agent_node (second pass — now sees tool result)
      │     LLM reasons on the ToolMessage
      │     → AIMessage(tool_calls=[{name:"compare_reports",...}])
      │
      ├─► tool_node
      │     executes compare_reports(...)
      │     → ToolMessage(content={trend:..., deltas:...})
      │
      ├─► agent_node (third pass)
      │     → AIMessage(content="Here is your analysis: ...")   ← no tool_calls
      │
      └─► END
              │
              ▼
        result dict: { messages, agent_outcome, visualizations, pdf_path, ... }
              │
              ▼
        streamlit_app.py updates session_state, re-renders chat
```

---

## State Schema

`ReportAnalyserState` (TypedDict) fields:

| Field | Type | Purpose |
|---|---|---|
| `messages` | `Annotated[list[BaseMessage], operator.add]` | Primary — the message list the LLM sees. ToolNode writes here automatically. |
| `chat_history` | `Annotated[Sequence[BaseMessage], operator.add]` | Display history for Streamlit |
| `input` | `str` | Raw user input text |
| `report1_path` / `report2_path` | `Optional[str]` | File paths injected by Streamlit |
| `report1_data` / `report2_data` | `Optional[dict]` | Parsed report dicts (filled by tools) |
| `comparison_results` | `Optional[dict]` | Output of `compare_reports` |
| `visualizations` | `Optional[list]` | Chart image paths |
| `pdf_report_path` / `pptx_report_path` | `Optional[str]` | Generated file paths |
| `agent_outcome` | `str` | Plain-text portion of last AIMessage (for UI) |
| `processing_status` | `str` | `idle \| analyzing \| complete \| error` |

---

## Tools

Tools are standard `@tool`-decorated functions. They are bound to the LLM via `llm.bind_tools(ALL_TOOLS)` in `nodes.py`. LangGraph's `ToolNode` executes them automatically when the LLM emits a `tool_calls` field.

```
agent/tools/
├── excel_parser_tool.py     parse_report, get_test_summary
├── comparison_tool.py       compare_reports, identify_regressions
├── visualization_tool.py    create_pass_fail_chart, create_trend_chart, create_pass_rate_gauge
└── report_generator_tool.py generate_pdf_report, generate_pptx_report
```

---

## LLM Service

`services/llm_service.py` creates a `ChatOpenAI` instance pointing at [OpenRouter](https://openrouter.ai), which provides a unified API for multiple model providers. Default model: `anthropic/claude-3.5-sonnet`.

To switch models, change `MODEL_NAME` in `.env`:
```
MODEL_NAME=openai/gpt-4o
MODEL_NAME=google/gemini-pro-1.5
MODEL_NAME=anthropic/claude-3-opus
```

---

## Extending the System

### Add a New Tool

1. Create a function with `@tool` decorator in an existing or new file under `agent/tools/`
2. Add it to the module's export list
3. Import and include it in `ALL_TOOLS` in `agent/tools/__init__.py`
4. The LLM will automatically be able to use it — no graph changes needed

### Add a New Graph Node

1. Write a function `my_node(state: ReportAnalyserState) -> dict` in `agent/nodes.py`
2. In `agent/graph.py`: `workflow.add_node("my_node", my_node)`
3. Add edges: `workflow.add_edge("agent", "my_node")` or a conditional edge
4. The node can do anything — call an API, write a file, send a notification

### Add a New UI Panel

1. Write a `render_my_panel()` function in `app/streamlit_app.py`
2. Call it from `main()` in the desired position
3. Read from `st.session_state` for data; write results back after `run_agent()`
