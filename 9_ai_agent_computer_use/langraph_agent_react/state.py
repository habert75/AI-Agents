"""
State definition for the ReAct pattern agent.

This module defines the state that flows through the graph nodes.
"""

from typing import TypedDict, List, Dict, Any, Optional, Tuple
from typing_extensions import Annotated
from langgraph.graph.message import add_messages


class AgentState(TypedDict):
    """State for the ReAct agent with automatic screenshot analysis.

    This state is passed between nodes and contains all information
    needed for the agent to make decisions and track progress.
    """

    # Conversation history - uses add_messages to append rather than replace
    messages: Annotated[list, add_messages]

    # Screen analysis data
    current_screenshot: Optional[str]  # Base64 encoded screenshot from last analysis
    parsed_elements: List[Dict[str, Any]]  # UI elements extracted by OmniParser
    annotated_screenshot: Optional[str]  # Base64 encoded annotated screenshot from OmniParser
    screen_dimensions: Optional[Tuple[int, int]]  # Screen dimensions (width, height) for coordinate conversion

    # Progress tracking
    iteration: int  # Current iteration number
    max_iterations: int  # Maximum allowed iterations before stopping
