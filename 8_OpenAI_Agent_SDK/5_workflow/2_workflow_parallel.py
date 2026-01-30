"""
Workflow Example: Parallel Processing

Demonstrates a workflow where multiple agents execute in parallel.
Results are collected and combined after all agents complete.

Pattern:
             ┌─> Agent1 ─┐
    Input -> ├─> Agent2 ─┤-> Combine -> Final Result
             └─> Agent3 ─┘

Use Case:
    Multi-perspective analysis: Get technical, business, and security reviews in parallel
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


# Custom async function for parallel execution
async def custom_parallel_analysis(proposal: str) -> str:
    """
    Custom async function that runs in parallel with agents.
    This demonstrates that you can mix your own async functions
    with agent calls in parallel workflows.

    Args:
        proposal: The proposal text to analyze

    Returns:
        Custom analysis result
    """
    # Simulate some async work (e.g., API call, database query, etc.)
    await asyncio.sleep(1)  # Simulated async operation

    # Your custom logic here - this can be anything:
    # - Custom business rules evaluation
    # - External service calls
    # - Database queries
    # - Complex calculations
    # - etc.

    word_count = len(proposal.split())
    char_count = len(proposal)

    analysis = f"""Custom Parallel Analysis:
- Word Count: {word_count}
- Character Count: {char_count}
- Complexity Score: {'High' if word_count > 20 else 'Medium' if word_count > 10 else 'Low'}
- Custom Metric: PASSED (based on custom business logic)
"""
    return analysis


async def main():
    print("=== Parallel Workflow Example ===\n")

    # Define specialized agents for parallel execution
    technical_reviewer = Agent(
        name="Technical Reviewer",
        instructions=(
            "You are a technical expert. Review the proposal from a technical "
            "feasibility perspective. Provide 2-3 key technical considerations. Be concise."
        ),
    )

    business_reviewer = Agent(
        name="Business Reviewer",
        instructions=(
            "You are a business analyst. Review the proposal from a business "
            "value and ROI perspective. Provide 2-3 key business insights. Be concise."
        ),
    )

    security_reviewer = Agent(
        name="Security Reviewer",
        instructions=(
            "You are a security expert. Review the proposal from a security "
            "and compliance perspective. Provide 2-3 key security concerns. Be concise."
        ),
    )

    synthesizer = Agent(
        name="Synthesizer",
        instructions=(
            "You are a decision maker. Given technical, business, and security reviews, "
            "synthesize them into a final recommendation (approve/reject) with brief reasoning."
        ),
    )

    # Proposal to review
    proposal = (
        "Build a new customer data platform that integrates with multiple third-party "
        "APIs and stores customer behavior analytics in a cloud database."
    )

    with trace("Parallel Review Workflow"):
        print("Phase 1: Parallel Reviews (Technical, Business, Security, Custom)")
        print("-" * 70)

        # Execute all reviews in parallel using asyncio.gather
        # This includes both agent calls AND custom async function
        technical_task = Runner.run(
            starting_agent=technical_reviewer,
            input=f"Review this proposal:\n{proposal}",
        )

        business_task = Runner.run(
            starting_agent=business_reviewer,
            input=f"Review this proposal:\n{proposal}",
        )

        security_task = Runner.run(
            starting_agent=security_reviewer,
            input=f"Review this proposal:\n{proposal}",
        )

        # Add custom async function to parallel execution
        custom_analysis_task = custom_parallel_analysis(proposal)

        # Wait for all parallel tasks to complete (agents + custom function)
        technical_result, business_result, security_result, custom_result = (
            await asyncio.gather(
                technical_task, business_task, security_task, custom_analysis_task
            )
        )

        print(f"Technical Review:\n{technical_result.final_output}\n")
        print(f"Business Review:\n{business_result.final_output}\n")
        print(f"Security Review:\n{security_result.final_output}\n")
        print(f"Custom Analysis:\n{custom_result}\n")

        print("Phase 2: Synthesize Results")
        print("-" * 70)

        # Combine all reviews into final synthesis (including custom analysis)
        combined_reviews = f"""
Technical Review:
{technical_result.final_output}

Business Review:
{business_result.final_output}

Security Review:
{security_result.final_output}

Custom Analysis:
{custom_result}
"""

        synthesis_result = await Runner.run(
            starting_agent=synthesizer,
            input=f"Based on these reviews, provide a final recommendation:\n{combined_reviews}",
        )

        print(f"Synthesizer Output:\n{synthesis_result.final_output}\n")

        # Phase 3: Custom Enhancement Node
        print("Phase 3: Custom Enhancement Node")
        print("-" * 70)
        enhanced_output = custom_enhancement_node(synthesis_result.final_output)
        print(f"Custom Node Output:\n{enhanced_output}\n")

    print("=" * 70)
    print("Parallel workflow completed!")
    print(
        "\nBenefits: All reviews (agents + custom function) executed simultaneously,"
    )
    print("reducing total execution time.")
    print(
        "\nNote: This demonstrates mixing agent calls with custom async functions"
    )
    print("in parallel workflows using asyncio.gather().")


if __name__ == "__main__":
    asyncio.run(main())
