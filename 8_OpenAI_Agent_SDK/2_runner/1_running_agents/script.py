# Running Agents
# Documentation: https://openai.github.io/openai-agents-python/running_agents/

from agents import Agent, Runner
import asyncio


async def main():
    # Create a simple agent
    agent = Agent(
        name="Demo Agent",
        instructions="You are a helpful assistant.",
    )

    print("=== Example 1: Async Run ===")
    # Standard async run
    result = await Runner.run(
        agent,
        "Say hello in three different languages."
    )
    print(f"Result: {result.final_output}\n")

    print("=== Example 2: Streaming Response ===")
    # Stream the response as it's generated
    async for chunk in Runner.run_streamed(agent, "Count from 1 to 5 slowly."):
        if hasattr(chunk, 'content'):
            print(chunk.content, end='', flush=True)
    print("\n")

    print("=== Example 3: Synchronous Run ===")
    # If you need synchronous execution (blocking)
    # Note: This is less common but useful in non-async contexts
    sync_result = Runner.run_sync(
        agent,
        "What is 2+2?"
    )
    print(f"Sync result: {sync_result.final_output}\n")

    print("=== Example 4: Run with Timeout ===")
    # Run with a timeout limit
    try:
        timeout_result = await asyncio.wait_for(
            Runner.run(agent, "Write a very long story..."),
            timeout=5.0
        )
        print(f"Completed: {timeout_result.final_output}")
    except asyncio.TimeoutError:
        print("Request timed out after 5 seconds\n")

    print("=== Example 5: Parallel Runs ===")
    # Run multiple agents in parallel
    tasks = [
        Runner.run(agent, "What is 10 + 5?"),
        Runner.run(agent, "What is 20 - 3?"),
        Runner.run(agent, "What is 7 * 8?"),
    ]
    results = await asyncio.gather(*tasks)
    for i, res in enumerate(results, 1):
        print(f"Parallel run {i}: {res.final_output}")


if __name__ == "__main__":
    asyncio.run(main())
