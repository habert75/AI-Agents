# Simplest Agent Without Tools
# Documentation: https://openai.github.io/openai-agents-python/

from agents import Agent, Runner
import asyncio
from dotenv import load_dotenv

load_dotenv()


# Create a simple agent with basic instructions
agent = Agent(
    name="Assistant",
    model="gpt-5-mini",
    instructions="You are a helpful assistant. Keep your responses clear and concise.",
)

# Run SYNC the agent with a simple query
result = Runner.run_sync(agent, "Explain what an AI agent is in one sentence.")

# Print the response
print(f"Agent response: {result.final_output}")
