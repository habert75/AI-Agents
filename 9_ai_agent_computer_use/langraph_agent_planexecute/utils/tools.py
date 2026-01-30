"""
Tools for the ReAct agent.

This module provides integration with MCP tools for comprehensive computer control.

Note: Screen analysis (take_screenshot) is handled automatically by the graph,
      so it's excluded from the available tools.
"""

import os
import sys
import asyncio
from typing import List

# Add parent directory to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from .mcp_client import get_mcp_tools


async def get_computer_tools_async():
    """Get all computer control tools from MCP server.

    Returns:
        List of all available MCP tools
    """
    # Get MCP tools (excluding screenshot as we handle that automatically)
    # This will create its own connection as needed
    mcp_tools = await get_mcp_tools(exclude=["take_screenshot"])

    print(f"🔧 Loaded {len(mcp_tools)} MCP tools: {[t.name for t in mcp_tools]}")

    return mcp_tools


def get_computer_tools():
    """Get all computer control tools from MCP server.

    Returns:
        List of all available MCP tools
    """
    try:
        loop = asyncio.get_event_loop()
        return loop.run_until_complete(get_computer_tools_async())
    except RuntimeError:
        # No event loop in this thread, create one
        return asyncio.run(get_computer_tools_async())
