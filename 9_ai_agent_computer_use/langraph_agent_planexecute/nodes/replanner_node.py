"""
Replanner node for the Plan-Execute agent.
Takes execution results and current screen state to decide next action.
"""

from typing import Dict, Any, Literal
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


def replanner_node(state: PlanExecuteState) -> Dict[str, Any]:
    """Analyze execution results and decide whether to continue, replan, or finish."""

    # Update node step counter and big cycle
    node_step = state.get("node_step_count", 0) + 1
    big_cycle = state.get("big_cycle_count", 1)

    print("\n" + "=" * 60)
    print(f"🔄 REPLANNING PHASE")
    print(f"🔄 Big Cycle: {big_cycle} | 📍 Node Step: {node_step}")
    print("=" * 60)

    # Get current state info
    current_step_index = state["current_step_index"]
    plan = state["plan"]
    replan_count = state.get("replan_count", 0)
    max_replans = state.get("max_replans", 3)

    # Check if we've exceeded max replans
    if replan_count >= max_replans:
        print(f"⚠️ Reached maximum replan limit ({max_replans})")

        # Return complete state update with all required fields
        return {
            "should_continue": False,
            "replan_count": replan_count,
            "task_completed": False,  # Mark as not completed since we hit the limit
            "messages": [
                SystemMessage(
                    content=f"Reached maximum replan limit ({max_replans}). Task could not be completed."
                )
            ],
            # Preserve current state to avoid issues
            "current_screenshot": state.get("current_screenshot"),
            "parsed_elements": state.get("parsed_elements"),
            "annotated_screenshot": state.get("annotated_screenshot"),
            "node_step_count": node_step,
        }

    # Get hierarchical logger and set context
    h_logger = get_hierarchical_logger()
    if h_logger:
        h_logger.start_node_step("replan", node_step, big_cycle)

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

        print(f"✅ Found {len(parsed_elements)} UI elements for replanning")

    # Create system prompt for replanning
    system_prompt = SystemMessage(
        content="""You are a replanning agent that analyzes execution results.

Your job is simple:
1. Look at the original task
2. Look at the current screen state
3. Decide: Is the task COMPLETELY DONE or NOT?

If the task is COMPLETE:
- All objectives have been achieved
- Example: If task was "Open notepad and write 'Hello world' and save as aaa.txt", then Notepad should have saved the file

If the task is NOT complete:
- Create or update the plan with remaining steps
- Consider what's on screen now and what still needs to be done

Output format:
DECISION: [COMPLETE|CONTINUE]
REASON: [Brief explanation]

If CONTINUE, also provide:
PLAN:
1. [Next step to do]
2. [Following step]
...

Keep the plan simple and actionable.
"""
    )

    # Prepare messages
    messages = [system_prompt]

    # Add original task
    messages.append(HumanMessage(content=f"Original Task: {state['original_task']}"))

    # Add current plan status
    plan_status = "\nCurrent Plan Status:\n"
    for i, step in enumerate(plan):
        status_icon = (
            "✅"
            if step["status"] == "completed"
            else "⏳" if i == current_step_index else "📋"
        )
        plan_status += f"{status_icon} Step {step['step_number']}: {step['description']} (Status: {step['status']})\n"
        if step.get("result"):
            plan_status += f"   Result: {step['result']}\n"

    messages.append(HumanMessage(content=plan_status))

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
        messages.append(HumanMessage(content="\n⚠️ No screen analysis available."))

    # Get LLM response
    llm = ChatOpenAI(model="gpt-4.1", temperature=0)
    # llm = AzureChatOpenAI(deployment_name="gpt-5-mini-deployment")

    response = llm.invoke(messages)
    decision_text = response.content.strip()

    print(f"\n📋 Replanning Decision:\n{decision_text}")

    # Log LLM interaction
    if h_logger:
        h_logger.log_llm_interaction(
            request_messages=messages,
            response=response,
            model_name="gpt-4o",
            metadata={
                "purpose": "replanning",
                "replan_count": replan_count,
                "current_step_index": current_step_index,
            },
        )

    # Parse the decision
    decision = "CONTINUE"  # default
    reason = ""
    new_plan = []

    lines = decision_text.split("\n")
    for i, line in enumerate(lines):
        if line.startswith("DECISION:"):
            decision_value = line.replace("DECISION:", "").strip().upper()
            if decision_value in ["CONTINUE", "COMPLETE"]:
                decision = decision_value
        elif line.startswith("REASON:"):
            reason = line.replace("REASON:", "").strip()
        elif line.startswith("PLAN:") and decision == "CONTINUE":
            # Parse the new plan
            step_number = 1
            for j in range(i + 1, len(lines)):
                plan_line = lines[j].strip()
                if plan_line and (plan_line[0].isdigit() or plan_line.startswith("-")):
                    step_description = plan_line.lstrip("0123456789.-").strip()
                    if step_description:
                        new_plan.append(
                            PlanStep(
                                step_number=step_number,
                                description=step_description,
                                status="pending",
                                result=None,
                            )
                        )
                        step_number += 1

    # Prepare state updates based on decision
    state_updates = {
        "messages": [response],
        "current_screenshot": screenshot,
        "parsed_elements": parsed_elements,
        "annotated_screenshot": annotated_screenshot,
        "node_step_count": node_step,
    }

    if decision == "COMPLETE":
        # Task is complete
        state_updates["should_continue"] = False
        state_updates["task_completed"] = True
        print("🎉 Task completed successfully!")
    else:  # CONTINUE
        # Update the plan with new steps
        if new_plan:
            state_updates["plan"] = new_plan
            state_updates["current_step_index"] = 0  # Start from first step of new plan
            state_updates["replan_count"] = replan_count + 1
            state_updates["should_continue"] = True
            # Increment big cycle count since we're starting a new execution cycle
            state_updates["big_cycle_count"] = big_cycle + 1

            # Count completed plan steps
            completed_plan_steps = sum(
                1 for step in state.get("plan", []) if step.get("status") == "completed"
            )
            total_old_plan_steps = len(state.get("plan", []))

            print(f"📝 Continuing with updated plan ({len(new_plan)} steps)")
            print(
                f"📈 Previous Plan Progress: {completed_plan_steps}/{total_old_plan_steps} steps were completed"
            )
            print(f"🔄 Starting Big Cycle {big_cycle + 1}")
        else:
            # No new plan provided, end
            state_updates["should_continue"] = False
            print("⚠️ No plan provided, ending execution")

    return state_updates


def should_continue_overall(state: PlanExecuteState) -> Literal["execute", "end"]:
    """Determine the next step in the overall process."""

    should_continue = state.get("should_continue", True)

    print(f"\n🔍 DEBUG: should_continue_overall called")
    print(f"   should_continue value: {should_continue}")
    print(f"   replan_count: {state.get('replan_count', 0)}")
    print(f"   max_replans: {state.get('max_replans', 3)}")

    if should_continue:
        print("   → Routing to: execute")
        return "execute"
    else:
        print("   → Routing to: end")
        return "end"
