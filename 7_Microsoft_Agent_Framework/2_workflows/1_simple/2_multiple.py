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
from datetime import datetime


api_key = os.getenv("TAVILY_API_KEY")

# model
model = OpenAIChatClient(
    model_id="gpt-5-mini",
    api_key=os.getenv("OPENAI_API_KEY"),
)


# Node 1
@executor(id="do_something_node")
async def do_something_node(query: str, ctx: WorkflowContext[str]) -> None:

    await ctx.set_shared_state("query", query)

    now = datetime.now()
    await ctx.send_message(f"Started at {now}")


# Node 1
@executor(id="prepare_query_node")
async def prepare_query_node(message: str, ctx: WorkflowContext[str]) -> None:

    query = await ctx.get_shared_state("query")

    messages = [
        ChatMessage(
            role="system",
            text="Improve the user query, so it can be used for a better search.",
        ),
        ChatMessage(
            role="user",
            text=f"User question: {query}, current Date: {datetime.now()}",
        ),
    ]

    response = await model.get_response(messages)
    improved_query = response.messages[-1].text

    await ctx.set_shared_state("improved_query", improved_query)

    # !!! IMPORTANT: Send message to next node
    # Otherwise, the workflow will not continue!
    await ctx.send_message(improved_query)


# Node 2
@executor(id="api_call_node")
async def api_call_node(improved_query: str, ctx: WorkflowContext[str]) -> None:

    async with MCPStreamableHTTPTool(
        name="Tavily MCP Server",
        url=f"https://mcp.tavily.com/mcp/?tavilyApiKey={api_key}",
    ) as mcp_tool:

        search_results = await mcp_tool.call_tool("search", query=improved_query)

    search_results_texts = [result.text for result in search_results]

    await ctx.set_shared_state("search_result", search_results_texts)

    # !!! IMPORTANT: Send message to next node
    # Otherwise, the workflow will not continue!
    await ctx.send_message(f"Done")


# Node 3
@executor(id="summarize_node")
async def summarize_node(message: str, ctx: WorkflowContext[str]) -> None:

    search_result = await ctx.get_shared_state("search_result")

    messages = [
        ChatMessage(
            role="system",
            text="You are an AI assistant focused on summarizing!",
        ),
        ChatMessage(
            role="user",
            text=f"Summarize for me this information: \n\n ===\n{search_result}\n===",
        ),
    ]

    response = await model.get_response(messages)
    summary = response.messages[-1].text

    await ctx.set_shared_state("summary", summary)

    # !!! IMPORTANT: Send message to next node
    # Otherwise, the workflow will not continue!
    await ctx.send_message(f"Done")


# Node 4
@executor(id="log_node")
async def log_node(message: str, ctx: WorkflowContext[str]) -> None:

    print("LogNode")

    print(ctx.shared_state.export_state())

    # No need to send message, this is the last node\
    # DONE


async def main():

    # Build the workflow
    workflow = (
        WorkflowBuilder()
        .set_start_executor(do_something_node)
        .add_edge(do_something_node, prepare_query_node)
        .add_edge(prepare_query_node, api_call_node)
        .add_edge(api_call_node, summarize_node)
        .add_edge(summarize_node, log_node)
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
        print("=== WORKFLOW EVENT ===")
        print(event)
        print("=== END WORKFLOW EVENT ===\n")

    shared_state = await workflow._shared_state.export_state()
    print("=== FINAL SHARED STATE ===")
    print(shared_state)
    print("=== END FINAL SHARED STATE ===")


if __name__ == "__main__":

    # Run standard execution
    asyncio.run(main())
