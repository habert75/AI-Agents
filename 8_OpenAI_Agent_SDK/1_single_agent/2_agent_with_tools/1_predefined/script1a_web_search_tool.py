# Predefined Tool: WebSearchTool
# Documentation: https://openai.github.io/openai-agents-python/tools/

from agents import Agent, Runner, WebSearchTool
import asyncio
from dotenv import load_dotenv

load_dotenv()


async def main():
    print("=== Web Search Tool Demo ===\n")

    # Create an agent with web search capability
    web_agent = Agent(
        name="Research Assistant",
        instructions="You help users find information on the web. Use web search to get current, real-time information.",
        tools=[WebSearchTool()],
    )

    print("Example 1: Current events")
    result1 = await Runner.run(
        web_agent,
        "What are the latest developments in artificial intelligence this week?",
    )
    print(f"Result: {result1.final_output}\n")

    print("Example 2: Factual information")
    result2 = await Runner.run(
        web_agent, "What is the current population of Tokyo, Japan?"
    )
    print(f"Result: {result2.final_output}\n")

    print("Example 3: Recent news")
    result3 = await Runner.run(web_agent, "What were the top tech news stories today?")
    print(f"Result: {result3.final_output}\n")

    print("=== WebSearchTool Benefits ===")
    print("✓ Access to real-time web information")
    print("✓ Up-to-date facts and current events")
    print("✓ No need to maintain a knowledge database")
    print("✓ Automatically retrieves and processes web content")
    print("✓ Great for questions requiring current information")


if __name__ == "__main__":
    asyncio.run(main())
