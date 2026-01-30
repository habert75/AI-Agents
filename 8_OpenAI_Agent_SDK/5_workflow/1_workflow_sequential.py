"""
Workflow Example: Sequential Processing

Demonstrates a workflow where agents are executed in a sequential chain.
Each agent processes the output from the previous agent.

Pattern:
    Agent1 -> Agent2 -> Agent3 -> Final Result

Use Case:
    Content creation pipeline: Research -> Write -> Edit
"""

import asyncio
from agents import Agent, Runner, trace
from dotenv import load_dotenv

load_dotenv()


# Custom node function - demonstrates integrating your own code into workflows
def custom_enhancement_node(agent_output: str) -> str:
    """
    Custom processing node that can be inserted into any workflow.
    This demonstrates that workflows can include your own Python functions,
    not just OpenAI Agent SDK objects.

    Args:
        agent_output: Output from previous agent or workflow step

    Returns:
        Enhanced version of the input with custom processing applied
    """
    # Your custom logic here - this can be anything:
    # - Data transformation
    # - External API calls
    # - Database operations
    # - Business logic
    # - etc.
    enhanced_output = f"Enhanced: {agent_output}"
    return enhanced_output


async def main():
    print("=== Sequential Workflow Example ===\n")

    # Define agents for sequential processing
    researcher = Agent(
        name="Researcher",
        instructions=(
            "You are a research agent. Research the given topic and provide "
            "key facts and insights in 2-3 bullet points. Be concise."
        ),
    )

    writer = Agent(
        name="Writer",
        instructions=(
            "You are a content writer. Take the research facts provided "
            "and write a brief, engaging paragraph (3-4 sentences) for a blog post."
        ),
    )

    editor = Agent(
        name="Editor",
        instructions=(
            "You are an editor. Review the provided content and improve it for "
            "clarity, grammar, and engagement. Keep it concise (3-4 sentences)."
        ),
    )

    # Sequential workflow with tracing
    topic = "the benefits of asynchronous programming in Python"

    with trace("Sequential Content Creation Workflow"):
        print("Step 1: Research")
        print("-" * 50)
        research_result = await Runner.run(
            starting_agent=researcher,
            input=f"Research this topic: {topic}",
        )
        print(f"Research Output:\n{research_result.final_output}\n")

        print("Step 2: Write")
        print("-" * 50)
        write_result = await Runner.run(
            starting_agent=writer,
            input=f"Based on this research, write a blog paragraph:\n\n{research_result.final_output}",
        )
        print(f"Writer Output:\n{write_result.final_output}\n")

        print("Step 3: Edit")
        print("-" * 50)
        edit_result = await Runner.run(
            starting_agent=editor,
            input=f"Edit this content:\n\n{write_result.final_output}",
        )
        print(f"Editor Output:\n{edit_result.final_output}\n")

        # Step 4: Custom Enhancement Node
        print("Step 4: Custom Enhancement Node")
        print("-" * 50)
        enhanced_output = custom_enhancement_node(edit_result.final_output)
        print(f"Custom Node Output:\n{enhanced_output}\n")

    print("=" * 50)
    print("Sequential workflow completed!")
    print(f"\nFinal polished content:\n{enhanced_output}")
    print("\nNote: The custom node demonstrates integrating your own code into workflows.")


if __name__ == "__main__":
    asyncio.run(main())
