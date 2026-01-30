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
        tools=[],
    )

    # Conversation Multi-Turn thread
    thread = agent.get_new_thread()

    # Chat messages
    messages = [
        ChatMessage(role="system", text="You are AI Assistant."),
        ChatMessage(role="user", text="Hey my name is Lukas. Tell me a joke."),
    ]
    result = await agent.run(messages, thread=thread)
    print(f"Result: {result}\n")

    messages = [
        ChatMessage(role="user", text="What is my name?"),
    ]
    result = await agent.run(messages, thread=thread)
    print(f"Result: {result}\n")


if __name__ == "__main__":
    import asyncio

    asyncio.run(main())
