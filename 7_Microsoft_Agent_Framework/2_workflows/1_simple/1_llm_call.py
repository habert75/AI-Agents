import asyncio
import os
from agent_framework import (
    WorkflowBuilder,
    WorkflowContext,
    WorkflowOutputEvent,
    executor,
    MCPStreamableHTTPTool,
    ChatMessage,
)
from agent_framework.openai import OpenAIChatClient


api_key = os.getenv("TAVILY_API_KEY")

# model
model = OpenAIChatClient(
    model_id="gpt-5-mini",
    api_key=os.getenv("OPENAI_API_KEY"),
)


# Node 1
@executor(id="joke_node")
async def joke_node(theme: str, ctx: WorkflowContext[str]) -> None:

    await ctx.set_shared_state("theme", theme)

    messages = [
        ChatMessage(role="system", text="You are a hilarious person!"),
        ChatMessage(role="user", text=f"Generate a joke on theme: {theme}"),
    ]

    response = await model.get_response(messages)

    await ctx.yield_output(response)

    # !!! IMPORTANT: Send message to next node
    # Otherwise, the workflow will not continue!
    await ctx.send_message(f"Done")


# Node 2
@executor(id="story_node")
async def story_node(message: str, ctx: WorkflowContext[str]) -> None:

    theme = await ctx.get_shared_state("theme")

    messages = [
        ChatMessage(role="system", text="You are a storyteller!"),
        ChatMessage(role="user", text=f"Generate a story for theme: {theme}"),
    ]

    response = await model.get_response(messages)

    await ctx.yield_output(response)

    # !!! IMPORTANT: Send message to next node
    # Otherwise, the workflow will not continue!
    await ctx.send_message(f"Done")


# Node 3
@executor(id="meme_node")
async def meme_node(message: str, ctx: WorkflowContext[str]) -> None:

    theme = await ctx.get_shared_state("theme")

    async with MCPStreamableHTTPTool(
        name="Tavily MCP Server",
        url=f"https://mcp.tavily.com/mcp/?tavilyApiKey={api_key}",
    ) as mcp_tool:

        messages = [
            ChatMessage(role="system", text="You are a meme searcher!"),
            ChatMessage(role="user", text=f"Find a meme for theme: {theme}"),
        ]

        # Sync
        response = await model.get_response(
            messages,
            tools=mcp_tool.functions,
            tool_choice="auto",
        )
        print(response)

    await ctx.yield_output(response)

    # No need to send message, this is the last node\
    # DONE


async def main():

    # Build the workflow
    workflow = (
        WorkflowBuilder()
        .set_start_executor(joke_node)
        .add_edge(joke_node, story_node)
        .add_edge(story_node, meme_node)
        .build()
    )

    print("Starting workflow...\n")

    # result = await workflow.run("space exploration")

    # print("\n=== WORKFLOW EVENTS ===")
    # for event in result:
    #     print("*****")
    #     print(event)
    #     print("*****")

    # print("\n=== WORKFLOW OUTPUTS ===")
    # outputs = result.get_outputs()
    # for output in outputs:
    #     print("---")
    #     print(output)
    #     print("---")

    async for event in workflow.run_stream("space exploration"):
        if isinstance(event, WorkflowOutputEvent):
            print("---")
            print(event.source_executor_id)
            print("---")
            print(event.data)
            print("---")


if __name__ == "__main__":

    # Run standard execution
    asyncio.run(main())
