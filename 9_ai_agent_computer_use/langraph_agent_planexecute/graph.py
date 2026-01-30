"""
Main graph assembly for the Plan-Execute agent.
Connects Plan, Execute, and Replanner nodes in a cycle.
"""

from langgraph.graph import StateGraph, END
from state import PlanExecuteState
from nodes.plan_node import plan_node
from nodes.execute_node import execute_node
from nodes.replanner_node import replanner_node, should_continue_overall


def create_plan_execute_graph():
    """Create the Plan-Execute agent graph."""
    
    # Create the graph
    graph = StateGraph(PlanExecuteState)
    
    # Add nodes
    graph.add_node("plan", plan_node)
    graph.add_node("execute", execute_node)
    graph.add_node("replan", replanner_node)
    
    # Set entry point
    graph.set_entry_point("plan")
    
    # Add edges
    # From plan, always go to execute
    graph.add_edge("plan", "execute")
    
    # From execute, always go to replan
    graph.add_edge("execute", "replan")
    
    # From replan, decide whether to continue
    graph.add_conditional_edges(
        "replan",
        should_continue_overall,
        {
            "execute": "execute",
            "end": END
        }
    )
    
    return graph.compile()