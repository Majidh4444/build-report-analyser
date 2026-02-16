"""
Agent Graph - LangGraph Workflow
==================================
Compatible with langgraph==0.0.20 + langchain-core==0.1.10

Architecture:
  START → agent_node → END

The agent_node uses AgentExecutor internally (which handles the
tool-calling loop), then updates state with all results.
A separate tool_node is NOT used here because langchain-core 0.1.10
does not support bind_tools() or structured tool_calls on ChatOpenAI.
The AgentExecutor IS the agent+tool loop — it is just encapsulated
inside a single graph node rather than split across two nodes.
"""

from langgraph.graph import StateGraph, END
from agent.state import ReportAnalyserState
from agent.nodes import agent_node, should_continue


def create_graph():
    workflow = StateGraph(ReportAnalyserState)

    workflow.add_node("agent", agent_node)
    workflow.set_entry_point("agent")

    workflow.add_conditional_edges(
        "agent",
        should_continue,
        {
            "end": END,
        },
    )

    graph = workflow.compile()
    print("✅ LangGraph graph compiled [agent_node → END]")
    return graph


report_analyser_graph = create_graph()
