import asyncio
from agent_framework import ChatAgent
from agent_framework.openai import OpenAIChatClient
from pydantic import BaseModel


class JokeOutput(BaseModel):
    joke: str
    category: str
    scale_of_funny: int


async def main():

    # model
    model = OpenAIChatClient(model_id="gpt-5-mini")

    # agent
    agent = ChatAgent(
        chat_client=model,
        instructions="You are an AI agent.",
        tools=[],
    )

    query = "Tell me a joke."
    print(f"User: {query}")
    result = await agent.run(query, response_format=JokeOutput)
    print(f"Result: {result}\n")


if __name__ == "__main__":
    import asyncio

    asyncio.run(main())
