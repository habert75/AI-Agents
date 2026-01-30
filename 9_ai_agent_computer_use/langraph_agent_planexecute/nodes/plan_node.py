"""
Plan node for the Plan-Execute agent.
Takes a screenshot, analyzes it, and creates a step-by-step plan.
"""

from typing import Dict, Any, List
import sys
import os

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from langchain_openai import ChatOpenAI, AzureChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage
from state import PlanExecuteState, PlanStep
from utils import (
    analyze_current_screen,
    format_elements_for_prompt,
)
from utils.hierarchical_logger import get_hierarchical_logger


def plan_node(state: PlanExecuteState) -> Dict[str, Any]:
    """Create an execution plan based on the task and current screen state."""

    # This is the first node, so it starts a new big cycle
    big_cycle = state.get("big_cycle_count", 0) + 1
    node_step = state.get("node_step_count", 0) + 1

    print("\n" + "=" * 60)
    print(f"📋 PLANNING PHASE")
    print(f"🔄 Big Cycle: {big_cycle} | 📍 Node Step: {node_step}")
    print("=" * 60)

    # Get hierarchical logger and set context
    h_logger = get_hierarchical_logger()
    if h_logger:
        h_logger.start_node_step("plan", node_step, big_cycle)

    # Analyze current screen
    (
        screenshot,
        parsed_elements,
        error,
        annotated_screenshot,
        screen_dimensions,
        cursor_position,
    ) = analyze_current_screen()

    if screenshot:
        # Log with hierarchical logger
        if h_logger:
            h_logger.log_action(
                action_type="screen_analysis",
                data={"element_count": len(parsed_elements)},
                screenshot=screenshot,
                annotated_screenshot=annotated_screenshot,
                parsed_elements=parsed_elements,
            )

        print(f"✅ Found {len(parsed_elements)} UI elements for planning")

    # Create system prompt for planning
    system_prompt = SystemMessage(
        content="""You are a computer control planning agent.

Your job is to create a step-by-step plan to accomplish the user's task.

Guidelines for creating a plan:
1. Break down the task into small, actionable steps
2. Each step should be a single action (e.g., "Click on File menu", "Type filename")
3. Consider the current state of the screen
4. Be specific about what UI elements to interact with
5. Keep the plan concise but complete
6. Number each step clearly

IMPORTANT NOTES:
- When you need to open Start menu, be specific: "Click on the Start button in the taskbar"
- When searching for programs, be clear: "Click in the search box and type 'Notepad'"
- If you see File Explorer is already open, plan to close it first if needed
- Always verify the current screen state before planning

Output your plan as a numbered list. Each step should be on a new line.
Example:
1. Click on the File menu
2. Select "Save As" option
3. Type the filename "document.txt"
4. Click the Save button

IMPORTANT: Only output the numbered plan, nothing else."""
    )

    # Prepare messages
    messages = [system_prompt]

    # Add the original task
    task_message = HumanMessage(content=f"Task: {state['original_task']}")
    messages.append(task_message)

    # Add current screen context with annotated screenshot
    if parsed_elements and annotated_screenshot:
        # Create multimodal message with both image and text
        message_content = [
            {
                "type": "text",
                "text": f"📱 CURRENT SCREEN STATE:\n{format_elements_for_prompt(parsed_elements, screen_dimensions, cursor_position)}",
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
            parsed_elements, screen_dimensions, cursor_position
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

    response = llm.invoke(messages)
    plan_text = response.content.strip()

    # Log LLM interaction
    if h_logger:
        h_logger.log_llm_interaction(
            request_messages=messages,
            response=response,
            model_name="gpt-4o",
            metadata={"purpose": "planning", "task": state["original_task"]},
        )

    print("\n📝 Generated Plan:")
    print(plan_text)

    # Parse the plan into steps
    plan_steps = []
    lines = plan_text.split("\n")
    step_number = 1

    for line in lines:
        line = line.strip()
        if line and (line[0].isdigit() or line.startswith("-")):
            # Remove numbering and bullet points
            step_description = line.lstrip("0123456789.-").strip()
            if step_description:
                plan_steps.append(
                    PlanStep(
                        step_number=step_number,
                        description=step_description,
                        status="pending",
                        result=None,
                    )
                )
                step_number += 1

    # Logging is handled by hierarchical logger

    return {
        "plan": plan_steps,
        "current_screenshot": screenshot,
        "parsed_elements": parsed_elements,
        "annotated_screenshot": annotated_screenshot,
        "messages": [response],
        "big_cycle_count": big_cycle,
        "node_step_count": node_step,
    }
