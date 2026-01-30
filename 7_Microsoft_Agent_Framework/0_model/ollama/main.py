import asyncio
import os
from agent_framework import ChatMessage
from agent_framework.openai import OpenAIChatClient

from dotenv import load_dotenv

load_dotenv()


async def main():
    client = OpenAIChatClient(
        api_key="none",  # just a placeholder, api_key is not used for local models
        base_url="http://localhost:11434/v1/",
        model_id="mistral",
    )

    messages = [
        ChatMessage(role="system", text="You are a helpful assistant."),
        ChatMessage(role="user", text="Tell me a joke."),
    ]

    response = await client.get_response(messages)
    print(response.messages[0].text)


if __name__ == "__main__":
    asyncio.run(main())
