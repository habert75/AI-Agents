"""
Main entry point for the Plan-Execute agent.
"""

import asyncio
import click
from typing import Optional
from datetime import datetime
import sys
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


# Add parent directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from state import PlanExecuteState
from graph import create_plan_execute_graph
from utils.hierarchical_logger import initialize_hierarchical_logger, get_hierarchical_logger
from utils.mcp_client import get_mcp_client


@click.command()
@click.option(
    "--task",
    required=True,
    help='The task to execute (e.g., "Open notepad and write Hello World")',
)
@click.option(
    "--max-replans",
    default=3,
    type=int,
    help="Maximum number of replanning attempts (default: 3)",
)
@click.option(
    "--max-execution-iterations",
    default=10,
    type=int,
    help="Maximum iterations per execution step (default: 10)",
)
@click.option(
    "--log-dir",
    default="agent_logs",
    help="Directory for saving logs (default: agent_logs)",
)
@click.option(
    "--session-id", default=None, help="Session ID for logging (default: timestamp)"
)
def main(
    task: str,
    max_replans: int,
    max_execution_iterations: int,
    log_dir: str,
    session_id: Optional[str],
):
    """Run the Plan-Execute agent with the specified task."""

    print("\n" + "=" * 60)
    print("🤖 Plan-Execute Agent")
    print("=" * 60)
    print(f"📋 Task: {task}")
    print(f"🔄 Max Replans: {max_replans}")
    print(f"⚡ Max Execution Iterations per Step: {max_execution_iterations}")
    print("=" * 60)

    # Initialize hierarchical logging
    if session_id is None:
        session_id = datetime.now().strftime("%Y%m%d_%H%M%S")
    h_logger = initialize_hierarchical_logger(session_id=session_id, log_dir=log_dir)

    try:
        # Initialize MCP client
        print("\n🔌 Initializing MCP client...")
        mcp_client = get_mcp_client()
        print("✅ MCP client ready")

        # Create the graph
        print("\n🏗️ Building Plan-Execute graph...")
        graph = create_plan_execute_graph()

        # Create initial state
        initial_state = PlanExecuteState(
            original_task=task,
            messages=[],
            plan=[],
            current_step_index=0,
            execution_iterations=0,
            max_execution_iterations=max_execution_iterations,
            replan_count=0,
            max_replans=max_replans,
            should_continue=True,
            current_screenshot=None,
            parsed_elements=[],
            annotated_screenshot=None,
            screen_dimensions=None,
            task_completed=False,
            big_cycle_count=0,
            node_step_count=0
        )

        # Run the graph
        print("\n🚀 Starting execution...\n")

        # Configure recursion limit based on expected iterations
        # Plan-Execute typically needs fewer recursions than pure ReAct
        expected_iterations = (max_execution_iterations * max_replans * 2) + 10
        config = {"recursion_limit": expected_iterations}

        final_state = initial_state
        current_plan = []
        for event in graph.stream(initial_state, config=config):
            # Display progress
            for node_name, node_output in event.items():
                if node_name == "plan":
                    current_plan = node_output.get("plan", [])
                    plan_steps = len(current_plan)
                    print(f"\n📊 Created plan with {plan_steps} steps")
                elif node_name == "execute":
                    # Progress is now shown in execute_node itself
                    pass
                elif node_name == "replan":
                    if not node_output.get("should_continue", True):
                        print("\n🏁 Process completed!")
                
                # Update final state
                final_state = {**final_state, **node_output}

        # Extract final metrics
        total_big_cycles = final_state.get("big_cycle_count", 1)
        total_node_steps = final_state.get("node_step_count", 0)
        task_completed = final_state.get("task_completed", False)
        
        print("\n" + "=" * 60)
        print(f"✅ AGENT EXECUTION SUMMARY")
        print(f"🔄 Total Big Cycles: {total_big_cycles}")
        print(f"📍 Total Node Steps: {total_node_steps}")
        print(f"🎯 Task Status: {'Completed' if task_completed else 'Not Completed'}")
        print(f"📁 Logs saved to: {h_logger.session_dir}")

        # Finalize hierarchical logger
        if h_logger:
            h_logger.finalize_session(task_completed)
            print(f"📂 Hierarchical logs: {h_logger.session_dir}")

        print("=" * 60)

    except KeyboardInterrupt:
        print("\n\n⚠️ Execution interrupted by user")
    except Exception as e:
        print(f"\n\n❌ Error during execution: {e}")
        import traceback

        traceback.print_exc()
    finally:
        # Clean up MCP server
        print("\n🧹 Cleaning up...")
        # MCP client cleanup happens automatically
        print("✅ Cleanup complete")


if __name__ == "__main__":
    main()
