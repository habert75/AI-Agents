"""
Main entry point for the simplified ReAct computer control agent.
"""

import os
import sys
import asyncio
from typing import Dict, Any
from dotenv import load_dotenv
from langchain_core.messages import HumanMessage

# Load environment variables
load_dotenv()

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from react_agent import create_react_graph
from state import AgentState
from utils.step_logger import initialize_step_logger, get_current_step_number


def run_task(task_description: str, max_iterations: int = 15):
    """Run a computer control task using the ReAct agent.

    Args:
        task_description: What the agent should do
        max_iterations: Maximum number of iterations
    """
    print("🚀 Simplified ReAct Agent - Computer Control")
    print("=" * 60)
    print(f"📋 Task: {task_description}")
    print(f"🔄 Max iterations: {max_iterations}")
    print("=" * 60)

    # Initialize logger
    logger = initialize_step_logger(log_dir="agent_logs_react")

    # Create graph
    graph = create_react_graph()

    # Initial state
    initial_state = AgentState(
        messages=[HumanMessage(content=task_description)],
        current_screenshot=None,
        parsed_elements=[],
        iteration=0,
        max_iterations=max_iterations,
    )

    print("\n🤖 Starting agent execution...\n")

    # Run the graph with higher recursion limit
    try:
        # Set recursion limit to 2x max_iterations + buffer
        # Each iteration involves: analyze -> agent -> tools -> analyze (multiple nodes)
        # So we need more than just max_iterations to avoid hitting the limit
        config = {"recursion_limit": max_iterations}
        for event in graph.stream(initial_state, config=config):
            # Print what's happening
            for node_name, node_output in event.items():
                next_step = get_current_step_number() + 1
                print(f"\n{'='*60}")
                print(f"📍 Node: {node_name} (will log as step {next_step})")
                print(f"{'='*60}")

                # Skip if node_output is None
                if node_output is None:
                    continue

                # Show messages
                if (
                    isinstance(node_output, dict)
                    and "messages" in node_output
                    and node_output["messages"]
                ):
                    for msg in node_output["messages"]:
                        if hasattr(msg, "content") and msg.content:
                            print(f"\n{type(msg).__name__}: {msg.content[:500]}...")
                        if hasattr(msg, "tool_calls") and msg.tool_calls:
                            print(
                                f"\n🔧 Tool calls: {[tc['name'] for tc in msg.tool_calls]}"
                            )

                # Show state updates
                if isinstance(node_output, dict):
                    if (
                        "current_screenshot" in node_output
                        and node_output["current_screenshot"]
                    ):
                        print("\n📸 Screenshot updated")
                    if (
                        "parsed_elements" in node_output
                        and node_output["parsed_elements"]
                    ):
                        print(
                            f"\n📊 Parsed {len(node_output['parsed_elements'])} UI elements"
                        )
                    if "iteration" in node_output:
                        step_num = get_current_step_number()
                        print(
                            f"\n🔢 Iteration: {node_output['iteration']}/{max_iterations} (Step {step_num})"
                        )

        print("\n" + "=" * 60)
        print("✅ Task completed!")

        # Generate report
        if logger:
            report_path = logger.generate_session_report()
            print(f"📄 Session logs saved to: {logger.get_session_directory()}")

    except KeyboardInterrupt:
        print("\n\n⚠️ Execution interrupted by user")
    except Exception as e:
        print(f"\n\n❌ Error: {e}")
        raise


def interactive_mode():
    """Run in interactive mode where user can give multiple tasks."""
    print("🚀 Simplified ReAct Agent - Interactive Mode")
    print("=" * 60)
    print("Enter your commands (type 'quit' to exit)")
    print("=" * 60)

    while True:
        try:
            user_input = input("\n👤 User: ").strip()

            if user_input.lower() in ["quit", "exit", "q"]:
                print("👋 Goodbye!")
                break

            if not user_input:
                continue

            run_task(user_input)

        except KeyboardInterrupt:
            print("\n👋 Goodbye!")
            break
        except Exception as e:
            print(f"❌ Error: {e}")


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(
        description="Simplified ReAct Computer Control Agent"
    )
    parser.add_argument(
        "--task",
        nargs="?",
        help="Task to execute (if not provided, runs in interactive mode)",
    )
    parser.add_argument(
        "--max-iterations",
        type=int,
        default=15,
        help="Maximum iterations (default: 15)",
    )

    args = parser.parse_args()

    if args.task:
        run_task(args.task, args.max_iterations)
    else:
        interactive_mode()
