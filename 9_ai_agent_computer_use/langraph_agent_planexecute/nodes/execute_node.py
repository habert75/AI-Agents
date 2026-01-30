"""
Execute node for the Plan-Execute agent.
This is a ReAct subgraph that executes a single step from the plan.
"""

from typing import Dict, Any, Literal
import sys
import os

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from langchain_openai import ChatOpenAI, AzureChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage, ToolMessage, AIMessage
from langgraph.graph import StateGraph
from state import PlanExecuteState
from utils import (
    analyze_current_screen,
    format_elements_for_prompt,
    get_computer_tools,
)
from utils.hierarchical_logger import get_hierarchical_logger

# Import local tool node
from .tool_node import ToolNode


def execute_agent_node(state: PlanExecuteState) -> Dict[str, Any]:
    """Agent node for executing a single plan step."""

    # Get current step
    current_step_index = state.get("current_step_index", 0)
    if current_step_index >= len(state.get("plan", [])):
        # No valid step to execute
        return {"messages": []}

    current_step = state["plan"][current_step_index]
    step_description = current_step["description"]
    small_cycle = state.get("execution_iterations", 0) + 1
    total_plan_steps = len(state.get("plan", []))

    print(f"\n{'─' * 50}")
    print(f"🔁 Small Cycle {small_cycle} (ReAct)")
    print(
        f"📋 Executing Plan Step {current_step['step_number']}/{total_plan_steps}: {step_description}"
    )
    print(f"{'─' * 50}")

    # Get hierarchical logger and start small cycle
    h_logger = get_hierarchical_logger()
    if h_logger and small_cycle > 0:
        h_logger.start_small_cycle(small_cycle)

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
                data={
                    "element_count": len(parsed_elements),
                    "small_cycle": small_cycle,
                },
                screenshot=screenshot,
                annotated_screenshot=annotated_screenshot,
                parsed_elements=parsed_elements,
            )

    # Create system prompt
    system_prompt = SystemMessage(
        content=f"""You are an efficient computer control agent executing a specific step.

Current Step: {step_description}

Your job is to execute ONLY this specific step. Do not try to complete the entire task.

WORKFLOW:
1. Screen is automatically analyzed - you see current UI state
2. Execute the specific step efficiently
3. VERIFY your action succeeded by checking the screen state

EFFICIENCY PRINCIPLES:
- Prefer keyboard shortcuts over mouse navigation when possible
- Win+R to open apps is faster than clicking through menus
- Common shortcuts: Alt+Tab, Ctrl+S, Alt+F4, Win+E
- Only click when no keyboard shortcut exists or when it's genuinely faster

READING UI ELEMENTS:
- Elements show as: [ID:n] type - Text: 'content' @ (x, y)
- IDs start from 0 and may not match visual annotations
- Coordinates (x, y) are element centers
- Use EXACTLY the coordinates shown
- Current cursor position is shown at the top of the screen state

CRITICAL: ALWAYS VALIDATE YOUR ACTIONS
- After typing → verify text appears on screen
- After clicking → verify expected UI change occurred
- If action failed → report it clearly"""
    )

    # Prepare messages - ensure we have complete AI/Tool message pairs
    state_messages = state["messages"]
    context_messages = []

    # Process messages to ensure complete AI/Tool pairs
    if len(state_messages) > 0:
        i = len(state_messages) - 1
        processed_indices = set()

        while i >= 0 and len(context_messages) < 10:
            if i in processed_indices:
                i -= 1
                continue

            msg = state_messages[i]

            # If it's an AI message with tool calls, we need to include all corresponding tool messages
            if (
                isinstance(msg, AIMessage)
                and hasattr(msg, "tool_calls")
                and msg.tool_calls
            ):
                # Collect this AI message and all its tool responses
                ai_msg_and_tools = [msg]
                processed_indices.add(i)

                # Look forward to find all tool responses for this AI message
                tool_call_ids = {tc["id"] for tc in msg.tool_calls}
                j = i + 1
                while j < len(state_messages) and tool_call_ids:
                    if j in processed_indices:
                        j += 1
                        continue

                    next_msg = state_messages[j]
                    if (
                        isinstance(next_msg, ToolMessage)
                        and next_msg.tool_call_id in tool_call_ids
                    ):
                        ai_msg_and_tools.append(next_msg)
                        tool_call_ids.remove(next_msg.tool_call_id)
                        processed_indices.add(j)
                    elif isinstance(next_msg, AIMessage):
                        # Stop if we hit another AI message
                        break
                    j += 1

                # Only add if we have all tool responses
                if not tool_call_ids:  # All tool calls have responses
                    context_messages.extend(reversed(ai_msg_and_tools))

            # If it's not a tool message and not an AI message with tool calls, add it
            elif not isinstance(msg, ToolMessage):
                context_messages.append(msg)
                processed_indices.add(i)

            i -= 1

        # Reverse to get chronological order
        context_messages.reverse()

    messages = [system_prompt] + context_messages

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
    tools = get_computer_tools()
    llm_with_tools = llm.bind_tools(tools)

    # Log what we're sending to the LLM
    print("\n🤔 AI is thinking...")
    print(f"   Plan Step: {current_step['step_number']}/{total_plan_steps}")
    print(f"   Task: {step_description}")
    print(f"   Screen elements detected: {len(parsed_elements)}")

    response = llm_with_tools.invoke(messages)

    # Log the AI's response
    if hasattr(response, "content") and response.content:
        print(
            f"\n💭 AI reasoning: {response.content[:200]}..."
            if len(response.content) > 200
            else f"\n💭 AI reasoning: {response.content}"
        )

    # Check if AI decided to use tools
    has_tool_calls = hasattr(response, "tool_calls") and len(response.tool_calls) > 0
    if has_tool_calls:
        print(f"\n🔧 AI decided to use tools:")
        for tool_call in response.tool_calls:
            print(f"   - {tool_call['name']}: {tool_call['args']}")
    else:
        print("\n❌ AI did not call any tools")

    # Log LLM interaction
    if h_logger:
        h_logger.log_llm_interaction(
            request_messages=messages,
            response=response,
            model_name="gpt-5-mini",
            metadata={
                "purpose": "execution",
                "step_description": step_description,
                "small_cycle": small_cycle,
                "has_tool_calls": has_tool_calls,
            },
        )

    # Update execution iterations
    execution_iterations = state.get("execution_iterations", 0) + 1

    return {
        "messages": [response],
        "execution_iterations": execution_iterations,
        "current_screenshot": screenshot,
        "parsed_elements": parsed_elements,
        "annotated_screenshot": annotated_screenshot,
        "screen_dimensions": screen_dimensions,
    }


def should_continue_execution(
    state: PlanExecuteState,
) -> Literal["execute_tools", "finish_step"]:
    """Determine whether to continue executing tools or finish the step."""
    messages = state.get("messages", [])
    if not messages:
        return "finish_step"

    last_message = messages[-1]

    # Check execution iteration limit
    execution_iterations = state.get("execution_iterations", 0)
    max_iterations = state.get("max_execution_iterations", 10)

    print(f"\n📊 ReAct Status:")
    print(f"   - Small Cycle: {execution_iterations}/{max_iterations}")

    if execution_iterations >= max_iterations:
        print(f"   ⏰ Reached maximum small cycles - finishing plan step")
        return "finish_step"

    # If last message has tool calls, execute them
    if hasattr(last_message, "tool_calls") and last_message.tool_calls:
        print(f"   🔧 Tool calls pending - executing tools")
        return "execute_tools"

    # If last message was from tools, continue execution
    if isinstance(last_message, ToolMessage):
        print(f"   🔄 Tool response received - continuing ReAct loop")
        return "execute_agent"

    # Otherwise, we're done with this step
    print(f"   ✅ Plan step completed - no more actions needed")
    return "finish_step"


def create_execute_subgraph():
    """Create the ReAct-style execution subgraph."""

    # Get tools
    tools = get_computer_tools()
    tool_node = ToolNode(tools)

    # Build subgraph
    execute_graph = StateGraph(PlanExecuteState)

    # Add nodes
    execute_graph.add_node("execute_agent", execute_agent_node)
    execute_graph.add_node("execute_tools", tool_node)

    # Set entry point
    execute_graph.set_entry_point("execute_agent")

    # Add edges
    execute_graph.add_conditional_edges(
        "execute_agent",
        should_continue_execution,
        {"execute_tools": "execute_tools", "finish_step": "__end__"},
    )

    # From tools, always go back to agent
    execute_graph.add_edge("execute_tools", "execute_agent")

    return execute_graph.compile()


def execute_node(state: PlanExecuteState) -> Dict[str, Any]:
    """Main execute node that runs the subgraph and updates step status."""

    # Update node step counter
    node_step = state.get("node_step_count", 0) + 1
    big_cycle = state.get("big_cycle_count", 1)

    print("\n" + "=" * 60)
    print(f"🚀 EXECUTION PHASE (ReAct Pattern)")
    print(f"🔄 Big Cycle: {big_cycle} | 📍 Node Step: {node_step}")
    print("=" * 60)

    # Check if we should continue - this prevents execution after hitting replan limit
    if not state.get("should_continue", True):
        print("⚠️ Execution halted - should_continue is False")
        return {
            "messages": [],
            "current_screenshot": state.get("current_screenshot"),
            "parsed_elements": state.get("parsed_elements", []),
            "annotated_screenshot": state.get("annotated_screenshot"),
            "node_step_count": node_step,
        }

    # Get hierarchical logger and set context
    h_logger = get_hierarchical_logger()
    if h_logger:
        h_logger.start_node_step("execute", node_step, big_cycle)

    # Execute the first step in the plan (replanner will provide updated plans)
    current_step_index = 0
    if current_step_index >= len(state["plan"]):
        print("⚠️ No steps in plan to execute")
        return {
            "messages": [],
            "current_screenshot": state.get("current_screenshot"),
            "parsed_elements": state.get("parsed_elements", []),
            "annotated_screenshot": state.get("annotated_screenshot"),
        }

    current_step = state["plan"][current_step_index]

    # Reset execution iterations for this step
    state_update = {"execution_iterations": 0}

    # Create and run the execution subgraph
    execute_subgraph = create_execute_subgraph()

    # Run the subgraph
    subgraph_state = {**state, **state_update}
    result = execute_subgraph.invoke(subgraph_state)

    # Determine execution result
    final_iterations = result.get("execution_iterations", 0)

    # Mark this plan step as completed
    plan = state["plan"]
    plan[current_step_index]["status"] = "completed"

    # Count completed plan steps
    completed_plan_steps = sum(1 for step in plan if step.get("status") == "completed")
    total_plan_steps = len(plan)

    print(f"\n{'═' * 60}")
    print(f"✅ EXECUTION PHASE COMPLETED")
    print(f"📊 Total Small Cycles: {final_iterations}")
    print(
        f"📋 Plan Step {current_step['step_number']}/{total_plan_steps}: {current_step['description']}"
    )
    print(
        f"📈 Plan Progress: {completed_plan_steps}/{total_plan_steps} steps completed"
    )
    print(f"{'═' * 60}")

    return {
        "messages": result.get("messages", []),
        "current_screenshot": result.get("current_screenshot"),
        "parsed_elements": result.get("parsed_elements", []),
        "annotated_screenshot": result.get("annotated_screenshot"),
        "node_step_count": node_step,
        "plan": plan,  # Return updated plan with completed status
    }
