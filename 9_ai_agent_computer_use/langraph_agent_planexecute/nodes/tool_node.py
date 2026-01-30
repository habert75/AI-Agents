"""
Tool execution node for the Plan-Execute agent.
Handles tool calls from the agent.
"""

from typing import Dict, Any
import sys
import os

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from langchain_core.messages import ToolMessage, AIMessage
from utils.hierarchical_logger import get_hierarchical_logger


class ToolNode:
    """
    A node that runs tools requested by the agent.
    Based on langgraph.prebuilt.ToolNode but simplified.
    """

    def __init__(self, tools):
        self.tools_by_name = {tool.name: tool for tool in tools}

    def __call__(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Execute tools based on the last message."""
        messages = state.get("messages", [])
        if not messages:
            return {"messages": []}

        last_message = messages[-1]
        if not isinstance(last_message, AIMessage) or not last_message.tool_calls:
            return {"messages": []}

        print(f"\n🔧 Executing {len(last_message.tool_calls)} tool calls...")
        outputs = []

        for tool_call in last_message.tool_calls:
            tool_name = tool_call["name"]
            tool_args = tool_call["args"]

            print(f"  → {tool_name}({tool_args})")

            try:
                tool = self.tools_by_name.get(tool_name)
                if not tool:
                    result = f"Tool '{tool_name}' not found"
                else:
                    result = tool.invoke(tool_args)
                    
                    # Track cursor position for mouse-related tools
                    if tool_name in ["mouse_click", "mouse_double_click", "mouse_right_click", "mouse_move", "mouse_drag"]:
                        try:
                            from utils.cursor_tracker import update_cursor_position
                            
                            # Extract coordinates based on tool
                            if tool_name in ["mouse_click", "mouse_double_click", "mouse_right_click", "mouse_move"]:
                                x = tool_args.get("x")
                                y = tool_args.get("y")
                                if x is not None and y is not None:
                                    update_cursor_position(x, y)
                            elif tool_name == "mouse_drag":
                                # For drag, update to the end position
                                to_x = tool_args.get("to_x")
                                to_y = tool_args.get("to_y")
                                if to_x is not None and to_y is not None:
                                    update_cursor_position(to_x, to_y)
                        except Exception as tracker_error:
                            print(f"  ⚠️ Could not track cursor position: {tracker_error}")

                # Log with hierarchical logger
                h_logger = get_hierarchical_logger()
                if h_logger:
                    # Take screenshot after tool execution if it's a UI action
                    ui_tools = ["mouse_click", "mouse_double_click", "keyboard_type", "keyboard_hotkey", "keyboard_press"]
                    if tool_name in ui_tools:
                        # Import here to avoid circular imports
                        import asyncio
                        from utils.screen_analyzer import analyze_current_screen
                        
                        # Brief delay to let UI update
                        import time
                        time.sleep(0.5)
                        
                        post_screenshot, post_elements, _, post_annotated, _, _ = analyze_current_screen()
                        
                        h_logger.log_action(
                            action_type=f"tool_{tool_name}",
                            data={
                                "tool": tool_name,
                                "args": tool_args,
                                "result": str(result)
                            },
                            screenshot=post_screenshot,
                            annotated_screenshot=post_annotated,
                            parsed_elements=post_elements
                        )
                    else:
                        h_logger.log_action(
                            action_type=f"tool_{tool_name}",
                            data={
                                "tool": tool_name,
                                "args": tool_args,
                                "result": str(result)
                            }
                        )


                outputs.append(
                    ToolMessage(
                        content=str(result),
                        name=tool_name,
                        tool_call_id=tool_call["id"],
                    )
                )
            except Exception as e:
                error_msg = f"Error executing {tool_name}: {str(e)}"
                print(f"  ❌ {error_msg}")


                outputs.append(
                    ToolMessage(
                        content=error_msg,
                        name=tool_name,
                        tool_call_id=tool_call["id"],
                    )
                )

        return {"messages": outputs}