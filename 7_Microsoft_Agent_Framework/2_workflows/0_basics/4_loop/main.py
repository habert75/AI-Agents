import asyncio
from typing import List
from datetime import datetime
from typing_extensions import Never
from agent_framework import (
    WorkflowBuilder,
    WorkflowContext,
    executor,
)


# Node 1
@executor(id="a")
async def node_a(message: str, ctx: WorkflowContext[int]) -> None:
    # shared state
    await ctx.set_shared_state("node_a", f"A - {datetime.now().strftime("%S.%f")}")

     # Yield output - this will be captured in the result
    await ctx.yield_output(f"Node A completed at {datetime.now()}")

    # !!! IMPORTANT: Send message to next node
    # Otherwise, the workflow will not continue!
    await ctx.send_message(0)



# Node 2
@executor(id="b")
async def node_b(counter: int, ctx: WorkflowContext[str]) -> None:
    # shared state
    await ctx.set_shared_state("node_b", f"B - {datetime.now().strftime("%S.%f")}")

     # Yield multiple outputs from same node
    await ctx.yield_output(f"Node B started processing")
    await ctx.yield_output(f"Node B completed at {datetime.now()}")

    # !!! IMPORTANT: Send message to next node
    # Otherwise, the workflow will not continue!
    await ctx.send_message(f"From B:")


# Node 3
@executor(id="c")
async def node_c(message: str, ctx: WorkflowContext[int]) -> None:
    # shared state
    await ctx.set_shared_state("node_c", f"C - {datetime.now().strftime("%S.%f")}")
    
    try:
        counter = await ctx.get_shared_state("counter")
    except KeyError:
        counter = 0

    counter += 1

    await ctx.set_shared_state("counter", counter)

    await ctx.yield_output(f"Node C completed at {datetime.now()}")

    # !!! IMPORTANT: Send message to next node
    # Otherwise, the workflow will not continue!
    await ctx.send_message(counter)


# Node 4
@executor(id="d")
async def node_d(counter: int, ctx: WorkflowContext[Never, str]) -> None:
    # shared state
    await ctx.set_shared_state("node_d", f"D - {datetime.now().strftime("%S.%f")}")

    await ctx.yield_output(f"Node D completed at {datetime.now()}")

    # Yield final output
    await ctx.yield_output(f"✅ Workflow completed successfully!")
    await ctx.yield_output(f"Final counter was: {counter}")

def should_go_to_b(counter: int) -> bool:
    if counter < 3:
        return True
    else:
        return False

def should_go_to_d(counter: int) -> bool:
    if counter < 3:
        return False
    else:
        return True
    


# Build the workflow
workflow = (
    WorkflowBuilder()
    .set_start_executor(node_a)
    .add_edge(node_a, node_b)
    .add_edge(node_b, node_c)
    .add_edge(node_c, node_b, condition=should_go_to_b)
    .add_edge(node_c, node_d, condition=should_go_to_d)
    .build()
)


async def main():


    print("Starting workflow...\n")

    result = await workflow.run("Message 1")

    print("\n=== WORKFLOW EVENTS ===")
    for event in result:
        print(event)

    print("\n=== WORKFLOW OUTPUTS ===")
    outputs = result.get_outputs()
    for output in outputs:
        print(output)

    # GET SHARED STATE - Option 1: Access entire state
    shared_state_dict = await workflow._shared_state.export_state()
    print("\n=== ALL SHARED STATE ===")
    for key, value in shared_state_dict.items():
        if not key.startswith('_'):  # Skip internal keys
            print(f"{key}: {value}")

    # GET SHARED STATE - Option 2: Access individual keys
    print("\n=== INDIVIDUAL VALUES ===")
    for node_name in ["node_a", "node_b", "node_c", "node_d"]:
        try:
            value = await workflow._shared_state.get(node_name)
            print(f"{node_name}: {value}")
        except KeyError:
            print(f"{node_name}: NOT FOUND")

    # GET SHARED STATE - Option 3: Check if key exists
    print("\n=== CHECK KEY EXISTENCE ===")
    has_node_a = await workflow._shared_state.has("node_a")
    print(f"Has 'node_a': {has_node_a}")

    has_nonexistent = await workflow._shared_state.has("nonexistent")
    print(f"Has 'nonexistent': {has_nonexistent}")

if __name__ == "__main__":

    # Run standard execution
    asyncio.run(main())
