"""
Agent reasoning node for the ReAct pattern.
"""

from typing import Dict, Any
import sys
import os

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from langchain_openai import ChatOpenAI, AzureChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage
from state import AgentState
from utils.tools import get_computer_tools
from utils.screen_analyzer import format_elements_for_prompt
from utils.step_logger import log_agent_reasoning


def agent_node(state: AgentState) -> Dict[str, Any]:
    """Main agent node that reasons and decides on actions."""

    # Create system prompt
    system_prompt = SystemMessage(
        content="""You are an efficient computer control agent using the ReAct pattern.

WORKFLOW:
1. Screen is automatically analyzed before each turn
2. You see UI elements with descriptions and coordinates  
3. Choose the most efficient action based on the task
4. Screen updates automatically after each action
5. VERIFY: Check the new screen state to confirm your action succeeded

CRITICAL: ALWAYS VALIDATE YOUR ACTIONS
- After typing text → verify the text appears on screen
- After clicking → verify the expected UI change occurred  
- After opening apps → verify the app window is visible
- If an action failed → try an alternative approach
- Never assume success without verification

EFFICIENCY PRINCIPLES:
1. Prefer keyboard shortcuts over mouse navigation when possible:
   - Open apps: Win+R → type app name → Enter (faster than clicking through Start menu)
   - Common shortcuts: Alt+Tab (switch apps), Ctrl+S (save), Alt+F4 (close), Win+E (File Explorer)
   - Navigation: Tab/Arrow keys often faster than mouse for forms and menus
   
2. Use mouse clicks when:
   - No keyboard shortcut exists
   - Target is visually easier to identify than navigate to
   - Clicking is genuinely faster (e.g., clicking a visible button vs multiple Tab presses)

3. Analyze current context before acting:
   - Check if requested app/window is already open
   - Look for existing search boxes or command interfaces
   - Consider if you're already where you need to be

READING UI ELEMENTS:
- Elements show as: [ID:n] type - Text: 'content' @ (x, y)
- Coordinates (x, y) are screen positions of element centers
- IDs start from 0 and may not match visual annotations
- Element list includes ALL detected items (up to 100)

DECISION PROCESS:
1. OBSERVE: What's on screen? What changed from last action?
2. PLAN: What's the most efficient next step?
3. ACT: Execute using appropriate tool
4. VERIFY: Did it work? Is the expected result visible?
5. ADAPT: If not, what alternative approach can you try?

IMPORTANT: 
- Never claim task completion without verifying results on screen
- If text should be visible but isn't, the typing likely failed
- If a window should open but didn't, the command may have failed
- Always read the screen state to confirm your actions"""
    )

    # Prepare messages
    messages = [system_prompt] + state["messages"]

    # Add current screen context with annotated screenshot
    parsed_elements = state.get("parsed_elements", [])
    annotated_screenshot = state.get("annotated_screenshot")
    screen_dimensions = state.get("screen_dimensions")

    if parsed_elements and annotated_screenshot:
        # Create multimodal message with both image and text
        message_content = [
            {
                "type": "text",
                "text": f"📱 CURRENT SCREEN STATE:\n{format_elements_for_prompt(parsed_elements, screen_dimensions)}",
            },
            {
                "type": "image_url",
                "image_url": {"url": f"data:image/png;base64,{annotated_screenshot}"},
            },
        ]
        messages.append(HumanMessage(content=message_content))
    elif parsed_elements:
        # Fallback to text-only if no annotated screenshot
        elements_context = format_elements_for_prompt(
            parsed_elements, screen_dimensions
        )
        messages.append(
            HumanMessage(content=f"\n📱 CURRENT SCREEN STATE:\n{elements_context}")
        )
    else:
        messages.append(
            HumanMessage(
                content="\n⚠️ No screen analysis available. The screen might be loading or inaccessible."
            )
        )

    # Get LLM response
    llm = ChatOpenAI(model="gpt-4.1", temperature=0)
    # llm = AzureChatOpenAI(deployment_name="gpt-5-mini-deployment")
    tools = get_computer_tools()
    llm_with_tools = llm.bind_tools(tools)

    response = llm_with_tools.invoke(messages)

    # Update iteration count
    iteration = state.get("iteration", 0) + 1

    # Log agent reasoning with LLM request and response
    has_tool_calls = hasattr(response, "tool_calls") and len(response.tool_calls) > 0
    log_agent_reasoning(
        messages=[response],
        has_tool_calls=has_tool_calls,
        iteration=iteration,
        llm_request=messages,  # Pass the full message list sent to LLM
        llm_response=response,  # Pass the raw LLM response
    )

    return {"messages": [response], "iteration": iteration}
