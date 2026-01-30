import asyncio
from agent_framework import ChatAgent, MCPStreamableHTTPTool
from agent_framework.openai import OpenAIChatClient
import yfinance as yf
from dotenv import load_dotenv

load_dotenv()


async def main():

    # model
    model = OpenAIChatClient(model_id="gpt-5-mini")

    # agent
    agent = ChatAgent(
        chat_client=model,
        instructions="You are an AI agent.",
        tools=MCPStreamableHTTPTool(  # Tools defined at agent creation
            name="Finance MCP Server",
            url="http://0.0.0.0:8055/mcp",
        ),
    )

    query = "What is a price of MSFT?"
    print(f"User: {query}")

    async with agent:
        # Sync
        result = await agent.run(query)
        print(f"Result: {result}\n")


if __name__ == "__main__":
    asyncio.run(main())
