"""
Agent Tools Package
Exports all available tools for the report analysis agent
"""
from agent.tools.excel_parser_tool import EXCEL_TOOLS
from agent.tools.comparison_tool import COMPARISON_TOOLS
from agent.tools.visualization_tool import VISUALIZATION_TOOLS
from agent.tools.report_generator_tool import REPORT_GENERATOR_TOOLS

# Combine all tools
ALL_TOOLS = (
    EXCEL_TOOLS +
    COMPARISON_TOOLS +
    VISUALIZATION_TOOLS +
    REPORT_GENERATOR_TOOLS
)

print(f"✅ Loaded {len(ALL_TOOLS)} tools for report analysis")
