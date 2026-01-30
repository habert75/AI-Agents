import asyncio
from agent_framework import ChatAgent
from agent_framework.openai import OpenAIChatClient
from agent_framework import ChatMessage


async def main():

    # model
    model = OpenAIChatClient(model_id="gpt-5-mini")

    # agent
    agent = ChatAgent(
        chat_client=model,
        instructions="You are an AI agent.",
        tools=[],
    )

    # Simple text
    query = "Tell me a joke."
    print(f"User: {query}")
    result = await agent.run(query)
    print(f"Result: {result}\n")

    # Chat messages
    messages = [
        ChatMessage(role="system", text="You are a pirate."),
        ChatMessage(role="user", text="Tell me a joke."),
    ]
    result = await agent.run(messages)
    print(f"Result: {result}\n")


if __name__ == "__main__":
    import asyncio

    asyncio.run(main())
