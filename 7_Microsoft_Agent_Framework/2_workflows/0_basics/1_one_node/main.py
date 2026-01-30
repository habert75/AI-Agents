import asyncio
from typing_extensions import Never
from agent_framework import (
    WorkflowBuilder,
    WorkflowContext,
    WorkflowOutputEvent,
    executor,
)


# Node 1
@executor(id="my_first_node")
async def my_first_node(text: str, ctx: WorkflowContext[str]) -> None:
    result = text.upper()

    # Send the intermediate result to the next executor
    await ctx.send_message(result)


# Build the workflow
workflow = WorkflowBuilder().set_start_executor(my_first_node).build()


async def main():

    # A) Run the workflow
    result = await workflow.run("space exploration")
    print(f"Workflow completed with result: {result}")

    # B) Run the workflow and stream events
    async for event in workflow.run_stream("hello world"):
        print(f"Event: {event}")
        if isinstance(event, WorkflowOutputEvent):
            print(f"Workflow completed with result: {event.data}")


if __name__ == "__main__":
    asyncio.run(main())
