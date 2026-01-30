import os
import asyncio
from agent_framework import ChatMessage, MCPStdioTool
from agent_framework.openai import OpenAIChatClient
from dotenv import load_dotenv

load_dotenv()


async def main():

    # model
    model = OpenAIChatClient(
        model_id="gpt-5-mini",
        api_key=os.getenv("OPENAI_API_KEY"),
    )

    messages = [
        ChatMessage(role="system", text="You are a helpful assistant."),
        ChatMessage(role="user", text="Find on the web: What is a price of MSFT?"),
    ]

    async with MCPStdioTool(
        name="Playwright MCP Server",
        command="npx",
        args=["@playwright/mcp@latest"],
    ) as mcp_tool:
        # Sync
        response = await model.get_response(
            messages,
            tools=mcp_tool.functions,
            tool_choice="auto",
        )
        print(response)


if __name__ == "__main__":
    asyncio.run(main())
