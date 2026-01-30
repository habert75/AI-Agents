"""
State definition for the Plan-Execute pattern agent.

This module defines the state that flows through the graph nodes.
"""

from typing import TypedDict, List, Dict, Any, Optional, Tuple
from typing_extensions import Annotated
from langgraph.graph.message import add_messages


class PlanStep(TypedDict):
    """A single step in the execution plan."""
    step_number: int
    description: str
    status: str  # "pending", "in_progress", "completed", "failed"
    result: Optional[str]  # Result of execution


class PlanExecuteState(TypedDict):
    """State for the Plan-Execute agent.
    
    This state is passed between nodes and contains the plan,
    execution status, and screen analysis data.
    """
    
    # Conversation history - uses add_messages to append rather than replace
    messages: Annotated[list, add_messages]
    
    # The execution plan
    plan: List[PlanStep]
    current_step_index: int  # Index of the step being executed
    
    # Screen analysis data
    current_screenshot: Optional[str]  # Base64 encoded screenshot from last analysis
    parsed_elements: List[Dict[str, Any]]  # UI elements extracted by OmniParser
    annotated_screenshot: Optional[str]  # Base64 encoded annotated screenshot from OmniParser
    screen_dimensions: Optional[Tuple[int, int]]  # Screen dimensions (width, height) for coordinate conversion
    
    # Execution tracking
    execution_iterations: int  # Iterations within current step execution
    max_execution_iterations: int  # Max iterations per step
    
    # Replanning tracking
    replan_count: int  # Number of times we've replanned
    max_replans: int  # Maximum allowed replans
    
    # Task information
    original_task: str  # The original task from the user
    task_completed: bool  # Whether the entire task is completed
    should_continue: bool  # Whether to continue with execution or end
    
    # Tracking for improved logging
    big_cycle_count: int  # Number of complete Plan->Execute->Replan cycles
    node_step_count: int  # Total number of node traversals (steps)