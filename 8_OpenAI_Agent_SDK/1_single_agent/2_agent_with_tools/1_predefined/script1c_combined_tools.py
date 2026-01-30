# Predefined Tools: Combined Usage (WebSearchTool + CodeInterpreterTool)
# Documentation: https://openai.github.io/openai-agents-python/tools/

from agents import Agent, Runner, WebSearchTool, CodeInterpreterTool
import asyncio
from dotenv import load_dotenv

load_dotenv()


async def main():
    print("=== Combined Tools Demo ===\n")

    # Create an agent with both web search and code execution capabilities
    multi_tool_agent = Agent(
        name="Multi-Tool Assistant",
        instructions="""You are a versatile assistant with both web search and code execution capabilities.
        - Use web search to find current information from the internet
        - Use code interpreter to perform calculations, data analysis, and execute algorithms
        - Combine both tools when needed to solve complex problems""",
        tools=[
            WebSearchTool(),
            CodeInterpreterTool(
                tool_config={"type": "code_interpreter", "container": {"type": "auto"}},
            ),
        ],
    )

    print("Example 1: Research + Calculate")
    result1 = await Runner.run(
        multi_tool_agent,
        "Search for the current price of Bitcoin in USD, then calculate how much 5.5 Bitcoins would be worth in czech crowns.",
    )
    print(f"Result: {result1.final_output}\n")

    print("Example 2: Find data + Analyze")
    result2 = await Runner.run(
        multi_tool_agent,
        "Search for the population of the top 5 largest cities in the world, then calculate the total population.",
    )
    print(f"Result: {result2.final_output}\n")

    print("Example 3: Research + Process")
    result3 = await Runner.run(
        multi_tool_agent,
        "Find the current exchange rates for USD to EUR, GBP, and JPY, then calculate the average rate.",
    )
    print(f"Result: {result3.final_output}\n")

    print("Example 4: Complex workflow")
    result4 = await Runner.run(
        multi_tool_agent,
        "Search for the heights of the 5 tallest buildings in the world, then sort them in descending order and calculate the average height.",
    )
    print(f"Result: {result4.final_output}\n")

    print("=== Combined Tools Benefits ===")
    print("✓ Solve complex problems requiring multiple capabilities")
    print("✓ Research online data and process it computationally")
    print("✓ Agent intelligently chooses the right tool for each step")
    print("✓ Build powerful workflows with tool chaining")
    print("✓ Real-time data + computational analysis")
    print("✓ Enhanced problem-solving capabilities")


if __name__ == "__main__":
    asyncio.run(main())
