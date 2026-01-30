"""
Basic Agent Visualization

This example demonstrates how to visualize a simple agent with tools using Graphviz.
The visualization shows the agent structure, tools, and their relationships.

Documentation: https://openai.github.io/openai-agents-python/visualization/
"""

from agents import Agent, function_tool
from agents.extensions.visualization import draw_graph


# Define custom tools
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
def calculate_sum(a: int, b: int) -> int:
    """Calculate the sum of two numbers.

    Args:
        a: First number
        b: Second number

    Returns:
        Sum of a and b
    """
    return a + b


@function_tool
def search_web(query: str) -> str:
    """Search the web for information.

    Args:
        query: Search query

    Returns:
        Search results
    """
    return f"Search results for: {query}"


def main():
    print("=== Basic Agent Visualization ===\n")

    # Create a simple agent with tools
    agent = Agent(
        name="Assistant",
        instructions="You are a helpful assistant with access to weather, calculator, and web search.",
        tools=[get_weather, calculate_sum, search_web],
    )

    print("Generating visualization...\n")

    # Generate and display the graph
    graph = draw_graph(agent)

    print("✓ Graph generated successfully!")
    print("\nThe graph shows:")
    print("  - Yellow box: Agent")
    print("  - Green ellipses: Tools")
    print("  - __start__ node: Entry point")
    print("  - __end__ node: Termination point")
    print("\n")

    # The graph is displayed automatically
    # To save it to a file, use:
    print("Saving graph to file...")
    draw_graph(agent, filename="agent_basic_graph")
    print("✓ Saved as 'agent_basic_graph.png'\n")

    # To view in a separate window (if supported):
    # draw_graph(agent).view()

    print("=== Graph Structure ===")
    print("The visualization includes:")
    print("  1. A start node (__start__) - entry point")
    print("  2. Agent node (yellow rectangle)")
    print("  3. Tool nodes (green ellipses)")
    print("  4. An end node (__end__) - termination point")
    print("  5. Dotted arrows from agent to tools")


if __name__ == "__main__":
    main()
