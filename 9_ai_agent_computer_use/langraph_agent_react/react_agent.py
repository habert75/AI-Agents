"""
Simplified ReAct agent graph assembly.
This module creates the ReAct pattern graph by combining the nodes.
"""

from typing import Literal
from langchain_core.messages import ToolMessage
from langgraph.graph import StateGraph
from state import AgentState
from utils.tools import get_computer_tools, get_computer_tools_async
from nodes import analyze_screen_node, agent_node, ToolNode


def should_continue(state: AgentState) -> Literal["tools", "analyze", "__end__"]:
    """Determine whether to continue to tools, analyze screen, or end."""
    messages = state.get("messages", [])
    if not messages:
        return "__end__"

    last_message = messages[-1]

    # Check iteration limit
    iteration = state.get("iteration", 0)
    max_iterations = state.get("max_iterations", 10)
    if iteration >= max_iterations:
        print(f"⏰ Reached maximum iterations ({max_iterations})")
        return "__end__"

    # If last message has tool calls, execute them
    if hasattr(last_message, "tool_calls") and last_message.tool_calls:
        return "tools"

    # If last message was from tools, go back to analyze screen
    if isinstance(last_message, ToolMessage):
        return "analyze"

    # Otherwise end
    return "__end__"


def create_react_graph():
    """Create the ReAct pattern graph with automatic screen analysis.

    The graph follows this pattern:
    1. Analyze screen (capture and parse UI elements)
    2. Agent reasons about what to do
    3. Execute tools if requested
    4. Loop back to analyze screen after tool execution
    """
    print("🏗️ Creating ReAct graph with automatic screen analysis...")

    # Get tools
    tools = get_computer_tools()

    # Create tool node instance
    tool_node = ToolNode(tools)

    # Build graph
    graph = StateGraph(AgentState)

    # Add nodes
    graph.add_node("analyze", analyze_screen_node)
    graph.add_node("agent", agent_node)
    graph.add_node("tools", tool_node)

    # Set entry point - always analyze screen first
    graph.set_entry_point("analyze")

    # From analyze, always go to agent
    graph.add_edge("analyze", "agent")

    # From agent, conditionally go to tools or end
    graph.add_conditional_edges(
        "agent",
        should_continue,
        {"tools": "tools", "__end__": "__end__"},
    )

    # From tools, check what to do next
    graph.add_conditional_edges(
        "tools", should_continue, {"analyze": "analyze", "__end__": "__end__"}
    )

    # Compile with higher recursion limit to support more iterations
    return graph.compile()
