"""
Agent Nodes — compatible with langchain-core 0.1.10 + langgraph 0.0.20
========================================================================
Uses AgentExecutor (create_openai_tools_agent) which works with the
installed package versions.  bind_tools() is NOT used — it requires
langchain-core >= 0.1.45.

The agent_node runs the full agent+tool loop via AgentExecutor, then
extracts results (text, chart paths, pdf, pptx) and writes them into
state.  The graph routes directly to END after this node completes.
"""

import os
import json
from typing import Any, Dict, List

from langchain.agents import AgentExecutor, create_openai_tools_agent
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage

from agent.state import ReportAnalyserState
from agent.tools import ALL_TOOLS
from services.llm_service import llm


# ── Prompt ─────────────────────────────────────────────────────────────────────
AGENT_PROMPT = ChatPromptTemplate.from_messages([
    ("system", """You are an expert report analysis assistant specialising in build quality and regression analysis.
Your role is to help engineers and team leads understand test results and make data-driven decisions.

YOUR TOOLS
----------
parse_report              — Extract statistics + failure details from an Excel report
get_test_summary          — Human-readable summary of a parsed report
compare_smoke_reports     — Delta analysis between two parsed reports
identify_regressions      — Highlight tests that regressed between reports
create_pass_fail_chart    — Pie-chart comparison of pass/fail/COK/NT across two reports
create_trend_chart        — Bar-chart showing count changes (delta) between reports
create_pass_rate_gauge    — Horizontal gauge of pass rate for a single report
generate_pdf_report       — Full PDF with executive summary, failure details, charts
generate_pptx_report      — PowerPoint presentation for leadership / meetings

STANDARD WORKFLOW (when two report paths are provided)
-------------------------------------------------------
1. Call parse_report for EACH file path
2. Call get_test_summary on each parsed result
3. Call compare_smoke_reports with both parsed results
4. Call create_pass_fail_chart + create_trend_chart
5. Call generate_pdf_report + generate_pptx_report if requested
6. Give a clear executive summary with key findings

IMPORTANT
---------
- Always parse reports BEFORE comparing or visualising them
- Report file paths will be provided in the user message in square brackets
- Focus on changes and trends, not just raw numbers
- Use emojis: ✅ ❌ ⚠️ 📊 📈 📉
"""),
    MessagesPlaceholder(variable_name="chat_history", optional=True),
    ("human", "{input}"),
    MessagesPlaceholder(variable_name="agent_scratchpad"),
])


def _make_executor() -> AgentExecutor:
    agent = create_openai_tools_agent(
        llm=llm,
        tools=ALL_TOOLS,
        prompt=AGENT_PROMPT,
    )
    return AgentExecutor(
        agent=agent,
        tools=ALL_TOOLS,
        verbose=True,
        handle_parsing_errors=True,
        max_iterations=15,
        return_intermediate_steps=True,
    )


def _extract_artefacts(intermediate_steps, state):
    """Scan tool outputs for generated file paths."""
    visualizations = list(state.get("visualizations") or [])
    pdf_path  = state.get("pdf_report_path")
    pptx_path = state.get("pptx_report_path")

    for action, observation in intermediate_steps:
        if not isinstance(observation, str):
            # tool returned a dict/list — serialise and scan
            observation = json.dumps(observation, default=str)

        obs = observation.strip()

        if any(k in obs for k in ("pass_fail_comparison", "trend_chart", "pass_rate_gauge")):
            # observation IS the file path
            if os.path.exists(obs) and obs not in visualizations:
                visualizations.append(obs)
        elif obs.endswith(".pdf") and os.path.exists(obs):
            pdf_path = obs
        elif obs.endswith(".pptx") and os.path.exists(obs):
            pptx_path = obs

    return visualizations or None, pdf_path, pptx_path


def agent_node(state: ReportAnalyserState) -> Dict[str, Any]:
    """
    Runs the full AgentExecutor loop (LLM + tools) and writes results
    back into state.  Always sets processing_status='complete' or 'error'
    so the graph routes to END.
    """
    user_input  = state.get("input", "")
    chat_history = list(state.get("chat_history") or [])
    r1 = state.get("report1_path")
    r2 = state.get("report2_path")

    # Append file paths to the input so the LLM knows where the files are
    enriched = user_input
    if r1 or r2:
        paths_already = (r1 or "") in user_input or (r2 or "") in user_input
        if not paths_already:
            lines = []
            if r1:
                lines.append(f"Report 1 path: {r1}")
            if r2:
                lines.append(f"Report 2 path: {r2}")
            enriched = user_input + "\n\n[" + " | ".join(lines) + "]"

    print(f"\n{'='*60}\n[AGENT NODE] input: {enriched[:120]}\n{'='*60}")

    try:
        executor = _make_executor()
        result   = executor.invoke({
            "input": enriched,
            "chat_history": chat_history,
        })

        output = result.get("output", "Analysis complete.")
        steps  = result.get("intermediate_steps", [])

        charts, pdf, pptx = _extract_artefacts(steps, state)

        return {
            "messages": [
                HumanMessage(content=user_input),
                AIMessage(content=output),
            ],
            "chat_history": [
                HumanMessage(content=user_input),
                AIMessage(content=output),
            ],
            "agent_outcome":     output,
            "tool_results":      [str(s) for s in steps],
            "visualizations":    charts,
            "pdf_report_path":   pdf,
            "pptx_report_path":  pptx,
            "processing_status": "complete",
        }

    except Exception as exc:
        import traceback
        err = f"⚠️ Agent error: {exc}"
        print(f"\n❌ AGENT NODE ERROR:\n{traceback.format_exc()}")
        return {
            "messages":          [HumanMessage(content=user_input), AIMessage(content=err)],
            "chat_history":      [HumanMessage(content=user_input), AIMessage(content=err)],
            "agent_outcome":     err,
            "tool_results":      [],
            "processing_status": "error",
        }


def should_continue(state: ReportAnalyserState) -> str:
    """Always end — AgentExecutor handles the tool loop internally."""
    return "end"
