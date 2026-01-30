"""
Tool execution node for the ReAct agent.
"""

import json
from typing import Dict, Any, List
import sys
import os

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from langchain_core.messages import ToolMessage
from state import AgentState
from utils.step_logger import log_tool_execution, get_current_step_number


class ToolNode:
    """A node that runs the tools requested in the last AIMessage."""

    def __init__(self, tools: list) -> None:
        self.tools_by_name = {tool.name: tool for tool in tools}

    def __call__(self, state: AgentState) -> Dict[str, Any]:
        messages = state["messages"]
        if not messages:
            raise ValueError("No messages found in state")
            
        last_message = messages[-1]
        if not hasattr(last_message, "tool_calls") or not last_message.tool_calls:
            return {"messages": []}
        
        outputs = []
        
        for tool_call in last_message.tool_calls:
            tool_name = tool_call["name"]
            tool_args = tool_call["args"]
            
            print(f"🔧 Executing tool: {tool_name} with args: {tool_args}")
            
            if tool_name not in self.tools_by_name:
                outputs.append(
                    ToolMessage(
                        content=json.dumps({"error": f"Tool '{tool_name}' not found"}),
                        name=tool_name,
                        tool_call_id=tool_call["id"],
                    )
                )
                continue
            
            try:
                # Execute tool normally
                result = self.tools_by_name[tool_name].invoke(tool_args)
                
                # Handle empty or None results
                if result is None:
                    result = {"success": True, "message": f"{tool_name} executed successfully"}
                elif isinstance(result, str):
                    # If result is a string, wrap it in a dict
                    result = {"success": True, "message": result}
                elif not isinstance(result, dict):
                    # Convert non-dict results to dict
                    result = {"success": True, "result": str(result)}
                
                # Log tool execution
                log_tool_execution(
                    tool_name=tool_name,
                    tool_args=tool_args,
                    result=result,
                    screenshot=state.get("current_screenshot")
                )
                
                outputs.append(
                    ToolMessage(
                        content=json.dumps(result),
                        name=tool_name,
                        tool_call_id=tool_call["id"],
                    )
                )
                
            except json.JSONDecodeError as e:
                error_result = {
                    "success": False,
                    "error": f"JSON parsing error: {str(e)}",
                    "tool": tool_name,
                    "args": tool_args
                }
                outputs.append(
                    ToolMessage(
                        content=json.dumps(error_result),
                        name=tool_name,
                        tool_call_id=tool_call["id"],
                    )
                )
            except Exception as e:
                error_result = {
                    "success": False,
                    "error": str(e),
                    "tool": tool_name,
                    "args": tool_args
                }
                outputs.append(
                    ToolMessage(
                        content=json.dumps(error_result),
                        name=tool_name,
                        tool_call_id=tool_call["id"],
                    )
                )
        
        return {"messages": outputs}