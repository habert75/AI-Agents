import asyncio
import os
from agent_framework import ChatMessage
from agent_framework.openai import OpenAIChatClient

from dotenv import load_dotenv

load_dotenv()


async def main():
    client = OpenAIChatClient(
        api_key=os.getenv("ANTHROPIC_API_KEY"),
        base_url="https://api.anthropic.com/v1/",
        model_id="claude-sonnet-4-20250514",
    )

    messages = [
        ChatMessage(role="system", text="You are a helpful assistant."),
        ChatMessage(role="user", text="Tell me a joke."),
    ]

    response = await client.get_response(messages)
    print(response.messages[0].text)


if __name__ == "__main__":
    asyncio.run(main())
