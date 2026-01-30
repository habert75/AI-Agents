"""
Agent Visualization with Handoffs

This example demonstrates how to visualize agents with handoff relationships.
Handoffs allow agents to transfer control to other specialized agents.

Documentation: https://openai.github.io/openai-agents-python/visualization/
"""

from agents import Agent, function_tool
from agents.extensions.visualization import draw_graph


# Tools for different agents
@function_tool
def translate_to_spanish(text: str) -> str:
    """Translate English text to Spanish.

    Args:
        text: Text to translate

    Returns:
        Spanish translation
    """
    # Mock translation
    translations = {
        "hello": "hola",
        "goodbye": "adiós",
        "thank you": "gracias",
    }
    return translations.get(text.lower(), f"[Spanish translation of: {text}]")


@function_tool
def translate_to_french(text: str) -> str:
    """Translate English text to French.

    Args:
        text: Text to translate

    Returns:
        French translation
    """
    # Mock translation
    translations = {
        "hello": "bonjour",
        "goodbye": "au revoir",
        "thank you": "merci",
    }
    return translations.get(text.lower(), f"[French translation of: {text}]")


@function_tool
def get_weather(city: str) -> str:
    """Get weather information.

    Args:
        city: City name

    Returns:
        Weather description
    """
    return f"The weather in {city} is sunny."


def main():
    print("=== Agent Visualization with Handoffs ===\n")

    # Create specialized agents
    spanish_agent = Agent(
        name="Spanish Agent",
        instructions="You only speak Spanish. Use the translation tool to help with Spanish.",
        tools=[translate_to_spanish],
    )

    french_agent = Agent(
        name="French Agent",
        instructions="You only speak French. Use the translation tool to help with French.",
        tools=[translate_to_french],
    )

    english_agent = Agent(
        name="English Agent",
        instructions="You only speak English.",
    )

    # Create a triage agent with handoffs to specialized agents
    triage_agent = Agent(
        name="Triage Agent",
        instructions="""You are a triage agent that routes requests to appropriate language specialists.
        - Handoff to Spanish Agent for Spanish language requests
        - Handoff to French Agent for French language requests
        - Handoff to English Agent for English requests
        You also have access to weather information.""",
        handoffs=[spanish_agent, french_agent, english_agent],
        tools=[get_weather],
    )

    print("Generating visualization with handoffs...\n")

    # Generate and display the graph
    graph = draw_graph(triage_agent)

    print("✓ Graph generated successfully!")
    print("\nThe graph shows:")
    print("  - Yellow boxes: Agents")
    print("  - Green ellipses: Tools")
    print("  - Solid arrows: Agent-to-agent handoffs")
    print("  - Dotted arrows: Tool invocations")
    print("  - __start__ and __end__ nodes")
    print("\n")

    # Save to file
    print("Saving graph to file...")
    draw_graph(triage_agent, filename="agent_handoffs_graph")
    print("✓ Saved as 'agent_handoffs_graph.png'\n")

    print("=== Handoff Structure ===")
    print("Triage Agent can handoff to:")
    print("  1. Spanish Agent → translate_to_spanish tool")
    print("  2. French Agent → translate_to_french tool")
    print("  3. English Agent → (no tools)")
    print("\nThe triage agent also has direct access to:")
    print("  - get_weather tool")
    print("\nThis creates a hierarchical structure where the triage agent")
    print("routes requests to specialized sub-agents.")


if __name__ == "__main__":
    main()
