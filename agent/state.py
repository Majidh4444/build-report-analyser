"""
Agent State Model
=================
ReportAnalyserState flows through every node in the LangGraph graph.

Compatible with langgraph 0.0.20+

`messages` is the primary list the LLM sees each turn.
`operator.add` on Annotated fields means each node only returns the
*new* items it produced — LangGraph merges them automatically.
"""

import operator
from typing import Annotated, Any, Dict, List, Optional, Sequence
from langchain_core.messages import BaseMessage
from typing_extensions import TypedDict


class ReportAnalyserState(TypedDict):
    # ── Primary message list (LLM input + tool results) ───────────────────
    messages: Annotated[List[BaseMessage], operator.add]

    # ── Legacy display history (kept for Streamlit chat rendering) ─────────
    chat_history: Annotated[Sequence[BaseMessage], operator.add]

    # ── Raw user input ──────────────────────────────────────────────────────
    input: str

    # ── Report file paths (set by Streamlit before invoking the graph) ──────
    report1_path: Optional[str]
    report2_path: Optional[str]

    # ── Parsed report data ──────────────────────────────────────────────────
    report1_data: Optional[Dict[str, Any]]
    report2_data: Optional[Dict[str, Any]]

    # ── Analysis results ────────────────────────────────────────────────────
    comparison_results: Optional[Dict[str, Any]]
    insights: Optional[str]
    recommendations: Optional[list]

    # ── Generated output artefacts ──────────────────────────────────────────
    visualizations: Optional[list]      # chart image paths
    pdf_report_path: Optional[str]
    pptx_report_path: Optional[str]

    # ── Agent execution bookkeeping ─────────────────────────────────────────
    agent_outcome: str                  # plain-text of last AI reply
    tool_results: list
    intermediate_steps: Annotated[list, operator.add]

    # ── Workflow metadata ───────────────────────────────────────────────────
    analysis_timestamp: Optional[str]
    processing_status: str   # idle | analyzing | complete | error
