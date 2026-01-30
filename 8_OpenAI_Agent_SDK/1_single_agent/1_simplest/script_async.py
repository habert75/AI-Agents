# Simplest Agent Without Tools
# Documentation: https://openai.github.io/openai-agents-python/

from agents import Agent, Runner
import asyncio
from dotenv import load_dotenv

load_dotenv()


async def main():
    # Create a simple agent with basic instructions
    agent = Agent(
        name="Assistant",
        model="gpt-5-mini",
        instructions="You are a helpful assistant. Keep your responses clear and concise.",
    )

    # Run ASYNC the agent with a simple query
    result = await Runner.run(agent, "Explain what an AI agent is in one sentence.")

    # Print the response
    print(f"Agent response: {result.final_output}")


if __name__ == "__main__":
    asyncio.run(main())
