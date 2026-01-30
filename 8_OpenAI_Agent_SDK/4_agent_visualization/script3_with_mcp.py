"""
Agent Visualization with MCP Servers

This example demonstrates how to visualize agents with MCP (Model Context Protocol) servers.
MCP servers provide external tools and resources to agents.

Documentation: https://openai.github.io/openai-agents-python/visualization/
MCP Documentation: https://openai.github.io/openai-agents-python/mcp/

Note: This example shows the visualization structure. To actually run MCP servers,
you'll need to install the corresponding packages (e.g., @modelcontextprotocol/server-filesystem).
"""

import os
from agents import Agent, function_tool
from agents.mcp.server import MCPServerStdio
from agents.extensions.visualization import draw_graph


# Custom tools
@function_tool
def get_weather(city: str) -> str:
    """Get the current weather for a city.

    Args:
        city: The name of the city

    Returns:
        Weather description
    """
    return f"The weather in {city} is sunny."


@function_tool
def calculate_distance(city1: str, city2: str) -> str:
    """Calculate distance between two cities.

    Args:
        city1: First city
        city2: Second city

    Returns:
        Distance in kilometers
    """
    return f"The distance between {city1} and {city2} is approximately 500 km."


def main():
    print("=== Agent Visualization with MCP Servers ===\n")

    # Create specialized agents
    spanish_agent = Agent(
        name="Spanish Agent",
        instructions="You only speak Spanish.",
    )

    english_agent = Agent(
        name="English Agent",
        instructions="You only speak English.",
    )

    # Create MCP server for filesystem access
    # Note: This requires @modelcontextprotocol/server-filesystem to be installed
    current_dir = os.path.dirname(os.path.abspath(__file__))
    samples_dir = os.path.join(current_dir, "sample_files")

    # Create sample_files directory if it doesn't exist
    os.makedirs(samples_dir, exist_ok=True)

    filesystem_server = MCPServerStdio(
        name="Filesystem Server",
        params={
            "command": "npx",
            "args": ["-y", "@modelcontextprotocol/server-filesystem", samples_dir],
        },
    )

    # Create another MCP server (example)
    # This is a hypothetical weather MCP server
    weather_server = MCPServerStdio(
        name="Weather API Server",
        params={
            "command": "npx",
            "args": ["-y", "@example/weather-server"],
        },
    )

    # Create a triage agent with tools, handoffs, AND MCP servers
    triage_agent = Agent(
        name="Triage Agent",
        instructions="""You are a triage agent that can:
        - Route language requests to appropriate agents
        - Access weather information via tools and MCP
        - Access filesystem via MCP server
        - Calculate distances between cities""",
        handoffs=[spanish_agent, english_agent],
        tools=[get_weather, calculate_distance],
        mcp_servers=[filesystem_server, weather_server],
    )

    print("Generating comprehensive visualization...\n")

    # Generate and display the graph
    graph = draw_graph(triage_agent)

    print("✓ Graph generated successfully!")
    print("\nThe graph shows:")
    print("  - Yellow boxes: Agents")
    print("  - Green ellipses: Custom Tools")
    print("  - Grey boxes: MCP Servers")
    print("  - Solid arrows: Agent-to-agent handoffs")
    print("  - Dotted arrows: Tool invocations")
    print("  - Dashed arrows: MCP server connections")
    print("\n")

    # Save to file
    print("Saving graph to file...")
    draw_graph(triage_agent, filename="agent_mcp_graph")
    print("✓ Saved as 'agent_mcp_graph.png'\n")

    print("=== Complete Agent Structure ===")
    print("\nTriage Agent has access to:")
    print("\n1. Handoffs (agent-to-agent):")
    print("   - Spanish Agent")
    print("   - English Agent")
    print("\n2. Custom Tools (function_tool):")
    print("   - get_weather")
    print("   - calculate_distance")
    print("\n3. MCP Servers (external resources):")
    print("   - Filesystem Server (file operations)")
    print("   - Weather API Server (external API)")

    print("\n=== MCP Server Benefits ===")
    print("MCP servers provide:")
    print("  ✓ Access to external systems and APIs")
    print("  ✓ Filesystem operations")
    print("  ✓ Database queries")
    print("  ✓ Third-party service integrations")
    print("  ✓ Standardized protocol for tool access")

    print("\n=== Note ===")
    print("To actually use MCP servers at runtime, install required packages:")
    print("  npm install -g @modelcontextprotocol/server-filesystem")
    print("\nSee: https://openai.github.io/openai-agents-python/mcp/")


if __name__ == "__main__":
    main()
