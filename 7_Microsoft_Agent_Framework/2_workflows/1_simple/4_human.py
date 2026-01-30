import asyncio
import os
from dataclasses import dataclass
from agent_framework import (
    WorkflowBuilder,
    WorkflowContext,
    WorkflowOutputEvent,
    RequestInfoEvent,
    executor,
    Executor,
    handler,
    response_handler,
    MCPStreamableHTTPTool,
    ChatMessage,
)
from agent_framework.openai import OpenAIChatClient


# -----------------------------------------------------------------------

# WARNING !!!

# Does not work with the current latest version of agent-framework - 1.0.0b251028

# Will start working with the next release >= 1.0.0b261030

# -----------------------------------------------------------------------


api_key = os.getenv("TAVILY_API_KEY")

# model
model = OpenAIChatClient(
    model_id="gpt-4o-mini",
    api_key=os.getenv("OPENAI_API_KEY"),
)


@dataclass
class HumanFeedbackRequest:
    """Request sent to the human for feedback on the joke."""

    prompt: str


# Node 1 - Joke Generator
@executor(id="joke_node")
async def joke_node(theme: str, ctx: WorkflowContext[str]) -> None:

    await ctx.set_shared_state("theme", theme)

    messages = [
        ChatMessage(role="system", text="You are a hilarious person!"),
        ChatMessage(role="user", text=f"Generate a joke on theme: {theme}"),
    ]

    response = await model.get_response(messages)

    await ctx.yield_output(response)

    # Send message to human feedback node
    await ctx.send_message("joke_ready")


# Node 2 - Human Feedback Node (as Executor class to support response_handler)
class HumanFeedbackExecutor(Executor):
    """Executor that requests human feedback on the joke."""

    def __init__(self, id: str | None = None):
        super().__init__(id=id or "human_feedback_node")

    @handler
    async def handle_joke(self, _message: str, ctx: WorkflowContext[str]) -> None:
        """Request human feedback on the joke."""

        # Request feedback from human
        await ctx.request_info(
            request_data=HumanFeedbackRequest(prompt="Do you like the joke?"),
            request_type=HumanFeedbackRequest,
            response_type=str,
        )

    @response_handler
    async def on_human_feedback(
        self,
        original_request: HumanFeedbackRequest,
        feedback: str,
        ctx: WorkflowContext[str],
    ) -> None:
        """Handle human feedback and route accordingly."""

        print(f"Feedback received: {feedback}")

        reply = feedback.strip().lower()

        if reply == "yes":
            # Continue to story node
            await ctx.send_message("approved", target_executor_id="story_node")
        else:
            # Go back to joke node with the original theme
            theme = await ctx.get_shared_state("theme")
            await ctx.send_message(theme, target_executor_id="joke_node")


# Node 3 - Story Generator
@executor(id="story_node")
async def story_node(_message: str, ctx: WorkflowContext[str]) -> None:

    theme = await ctx.get_shared_state("theme")

    messages = [
        ChatMessage(role="system", text="You are a storyteller!"),
        ChatMessage(role="user", text=f"Generate a story for theme: {theme}"),
    ]

    response = await model.get_response(messages)

    await ctx.yield_output(response)

    # Send message to next node
    await ctx.send_message("Done")


# Node 4 - Meme Generator
@executor(id="meme_node")
async def meme_node(_message: str, ctx: WorkflowContext[str]) -> None:

    theme = await ctx.get_shared_state("theme")

    async with MCPStreamableHTTPTool(
        name="Tavily MCP Server",
        url=f"https://mcp.tavily.com/mcp/?tavilyApiKey={api_key}",
    ) as mcp_tool:

        messages = [
            ChatMessage(role="system", text="You are a meme searcher!"),
            ChatMessage(role="user", text=f"Find a meme for theme: {theme}"),
        ]

        response = await model.get_response(
            messages,
            tools=mcp_tool.functions,
            tool_choice="auto",
        )
        print(response)

    await ctx.yield_output(response)

    # No need to send message, this is the last node


async def main():

    # Create executor instances
    human_feedback = HumanFeedbackExecutor(id="human_feedback_node")

    # Build the workflow with human feedback loop
    workflow = (
        WorkflowBuilder()
        .set_start_executor(joke_node)
        .add_edge(joke_node, human_feedback)
        # Human feedback routes to either story_node (yes) or back to joke_node (no)
        .add_edge(human_feedback, story_node)
        .add_edge(human_feedback, joke_node)
        .add_edge(story_node, meme_node)
        .build()
    )

    print("Starting workflow with human-in-the-loop...\n")

    # Human in the loop: alternate between workflow execution and collecting responses
    pending_responses: dict[str, str] | None = None
    workflow_complete = False

    theme = "space exploration"

    while not workflow_complete:
        # First iteration uses run_stream, subsequent use send_responses_streaming
        stream = (
            workflow.send_responses_streaming(pending_responses)
            if pending_responses
            else workflow.run_stream(theme)
        )

        events = [event async for event in stream]
        pending_responses = None

        # Collect human requests
        requests: list[tuple[str, str]] = []  # (request_id, prompt)
        for event in events:
            if isinstance(event, RequestInfoEvent) and isinstance(
                event.data, HumanFeedbackRequest
            ):
                requests.append((event.request_id, event.data.prompt))
            elif isinstance(event, WorkflowOutputEvent):
                print("---")
                print(f"Output from: {event.source_executor_id}")
                print("---")
                print(event.data)
                print("---")

        # If we have human requests, prompt the user
        if requests:
            responses: dict[str, str] = {}
            for req_id, prompt in requests:
                print(f"\nHuman Input Required: {prompt}")
                answer = input("Your answer (yes/no): ").strip()  # noqa: ASYNC250
                responses[req_id] = answer
            pending_responses = responses
        else:
            # No more requests, workflow is complete
            workflow_complete = True

    print("\nWorkflow completed!")


if __name__ == "__main__":
    # Run with human-in-the-loop execution
    asyncio.run(main())
