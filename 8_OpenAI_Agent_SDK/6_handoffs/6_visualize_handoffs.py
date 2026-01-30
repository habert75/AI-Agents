"""
Visualizing Agent Handoffs

Demonstrates how to visualize agent handoff relationships using the
visualization extension. This helps you understand the structure of your
multi-agent system.

Pattern:
    Generate visual graph showing:
    - Agents (yellow boxes)
    - Tools (green ellipses)
    - Handoffs (solid arrows)
    - Tool calls (dotted arrows)

Use Case:
    Documentation, debugging, and understanding complex agent architectures.

Documentation: https://openai.github.io/openai-agents-python/visualization/
"""

from agents import Agent, function_tool
from agents.extensions.visualization import draw_graph


# Define some tools
@function_tool
def check_order_status(order_id: str) -> str:
    """Check the status of an order.

    Args:
        order_id: Order ID

    Returns:
        Order status
    """
    return f"Order {order_id} is in transit. Expected delivery: March 15, 2024."


@function_tool
def process_return(order_id: str, reason: str) -> str:
    """Process a return request.

    Args:
        order_id: Order ID
        reason: Return reason

    Returns:
        Return confirmation
    """
    return f"Return initiated for order {order_id}. Return ID: RET-{order_id}. Reason: {reason}"


@function_tool
def track_shipment(order_id: str) -> str:
    """Track shipment location.

    Args:
        order_id: Order ID

    Returns:
        Tracking information
    """
    return f"Order {order_id} is currently in Chicago, IL. Last updated: 2 hours ago."


@function_tool
def process_refund(order_id: str, amount: float) -> str:
    """Process a refund.

    Args:
        order_id: Order ID
        amount: Refund amount

    Returns:
        Refund confirmation
    """
    return f"Refund of ${amount} processed for order {order_id}. Funds will arrive in 3-5 business days."


def main():
    print("=== Visualizing Agent Handoffs ===\n")

    # Create specialized agents
    order_agent = Agent(
        name="Order Agent",
        instructions="Handle order status and tracking inquiries.",
        tools=[check_order_status, track_shipment],
    )

    returns_agent = Agent(
        name="Returns Agent",
        instructions="Handle returns and refunds.",
        tools=[process_return, process_refund],
    )

    escalation_agent = Agent(
        name="Escalation Agent",
        instructions="Handle complex issues that require human intervention.",
    )

    # Create main support agent with handoffs
    support_agent = Agent(
        name="Support Agent",
        instructions=(
            "You are a customer support agent. Route requests:\n"
            "- Order questions -> Order Agent\n"
            "- Returns/refunds -> Returns Agent\n"
            "- Complex issues -> Escalation Agent"
        ),
        handoffs=[order_agent, returns_agent, escalation_agent],
    )

    print("Generating visualization of support agent system...\n")

    # Generate and save the visualization
    graph = draw_graph(support_agent)

    print("✓ Graph generated successfully!")
    print("\nVisualization Legend:")
    print("  - Yellow boxes: Agents")
    print("  - Green ellipses: Tools/Functions")
    print("  - Solid arrows: Agent-to-agent handoffs")
    print("  - Dotted arrows: Agent-to-tool connections")
    print("  - __start__ node: Entry point")
    print("  - __end__ node: Completion point")

    # Save to file
    filename = "handoffs_support_system"
    print(f"\nSaving graph to '{filename}.png'...")
    draw_graph(support_agent, filename=filename)
    print(f"✓ Saved as '{filename}.png'\n")

    print("=" * 70)
    print("Agent Architecture:")
    print("=" * 70)
    print("Support Agent (entry point)")
    print("  ├─ handoff to → Order Agent")
    print("  │                ├─ tool → check_order_status")
    print("  │                └─ tool → track_shipment")
    print("  ├─ handoff to → Returns Agent")
    print("  │                ├─ tool → process_return")
    print("  │                └─ tool → process_refund")
    print("  └─ handoff to → Escalation Agent")
    print("                   └─ (no tools)")

    print("\n" + "=" * 70)
    print("More Complex Example: Multi-Level with Conditional Handoffs")
    print("=" * 70)

    # Create a more complex hierarchical system
    network_specialist = Agent(
        name="Network Specialist",
        instructions="Diagnose network issues.",
        tools=[],  # Would have network diagnostic tools
    )

    database_specialist = Agent(
        name="Database Specialist",
        instructions="Diagnose database issues.",
        tools=[],  # Would have database diagnostic tools
    )

    technical_dept = Agent(
        name="Technical Department",
        instructions="Route technical issues to specialists.",
        handoffs=[network_specialist, database_specialist],
    )

    sales_dept = Agent(
        name="Sales Department",
        instructions="Handle sales inquiries.",
        tools=[],  # Would have sales tools
    )

    main_triage = Agent(
        name="Main Triage",
        instructions="Route to appropriate department.",
        handoffs=[technical_dept, sales_dept],
    )

    print("\nGenerating multi-level hierarchy visualization...\n")
    filename_multilevel = "handoffs_multilevel"
    draw_graph(main_triage, filename=filename_multilevel)
    print(f"✓ Saved as '{filename_multilevel}.png'\n")

    print("Multi-Level Architecture:")
    print("Main Triage")
    print("  ├─ handoff to → Technical Department")
    print("  │                ├─ handoff to → Network Specialist")
    print("  │                └─ handoff to → Database Specialist")
    print("  └─ handoff to → Sales Department")

    print("\n" + "=" * 70)
    print("Visualization Benefits:")
    print("=" * 70)
    print("✓ Documentation: Visual representation of agent architecture")
    print("✓ Debugging: Identify handoff paths and tool availability")
    print("✓ Communication: Share system design with team members")
    print("✓ Planning: Design agent systems before implementing")
    print("✓ Maintenance: Understand existing systems quickly")

    print("\n" + "=" * 70)
    print("Tips for Using Visualizations:")
    print("=" * 70)
    print("1. Start with simple agents and gradually add complexity")
    print("2. Use clear, descriptive agent and tool names")
    print("3. Generate visualizations during design phase")
    print("4. Update visualizations when making architectural changes")
    print("5. Include in documentation for onboarding new developers")
    print("6. Use to identify potential bottlenecks or missing handoffs")

    print("\nVisualization completed! Check the generated PNG files.")


if __name__ == "__main__":
    main()
