"""
Workflow Example: Loop Processing

Demonstrates a workflow with iterative refinement using loops.
An evaluator provides feedback until quality criteria are met.

Pattern:
    Input -> Generator -> Evaluator -> (if pass) Output
                ↑             |
                └─────────────┘ (if fail, loop with feedback)

Use Case:
    Iterative content improvement: Generate -> Evaluate -> Refine until quality threshold met
"""

import asyncio
from pydantic import BaseModel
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


# Structured output for evaluation
class Evaluation(BaseModel):
    """Evaluation result with quality score."""

    score: int  # 1-10
    passed: bool  # True if score >= 8
    feedback: str


async def main():
    print("=== Loop Workflow Example ===\n")

    # Generator agent that creates content
    generator = Agent(
        name="Content Generator",
        instructions=(
            "You are a content generator. Create a professional email based on the request. "
            "If feedback is provided, improve the email based on that feedback."
        ),
    )

    # Evaluator agent with structured output
    evaluator = Agent(
        name="Quality Evaluator",
        instructions=(
            "You are a quality evaluator. Evaluate the email on professionalism, "
            "clarity, and tone. Score from 1-10. Pass if score >= 8. "
            "Provide specific feedback for improvement if it doesn't pass."
        ),
        output_type=Evaluation,
    )

    # Email request
    request = "Write a professional email to a client apologizing for a delayed shipment and offering a 10% discount on their next order."

    max_iterations = 3
    iteration = 0

    with trace("Loop Workflow - Iterative Refinement"):
        # Initialize conversation history
        input_items: list = [{"role": "user", "content": request}]

        while iteration < max_iterations:
            iteration += 1
            print(f"\n{'=' * 70}")
            print(f"Iteration {iteration}")
            print("=" * 70)

            # Step 1: Generate content
            print("\nStep 1: Generate Content")
            print("-" * 70)
            generation_result = await Runner.run(
                starting_agent=generator, input=input_items
            )
            generated_content = generation_result.final_output
            print(f"Generated:\n{generated_content}\n")

            # Step 2: Evaluate quality
            print("Step 2: Evaluate Quality")
            print("-" * 70)
            evaluation_result = await Runner.run(
                starting_agent=evaluator,
                input=f"Evaluate this email:\n\n{generated_content}",
            )
            evaluation: Evaluation = evaluation_result.final_output

            print(f"Score: {evaluation.score}/10")
            print(f"Passed: {evaluation.passed}")
            print(f"Feedback: {evaluation.feedback}")

            # Step 3: Check if quality threshold met
            if evaluation.passed:
                print("\n✓ Quality threshold met! Exiting loop.")
                final_content = generated_content
                break
            else:
                print("\n⚠ Quality threshold not met. Providing feedback for refinement.")
                # Add feedback to input for next iteration
                input_items = generation_result.to_input_list()
                input_items.append(
                    {
                        "role": "user",
                        "content": f"Improve the email based on this feedback:\n{evaluation.feedback}",
                    }
                )
        else:
            # Max iterations reached without passing
            print("\n⚠ Max iterations reached. Using last generated content.")
            final_content = generated_content

        # Step 4: Custom Enhancement Node (after loop completion)
        print("\nStep 4: Custom Enhancement Node")
        print("-" * 70)
        enhanced_output = custom_enhancement_node(final_content)
        print(f"Custom Node Output:\n{enhanced_output}\n")

    print("\n" + "=" * 70)
    print("Loop workflow completed!")
    print(f"Total iterations: {iteration}")
    print(f"\nFinal Email:\n{enhanced_output}")
    print("\nKey Concept: Use while loops with quality checks to iteratively")
    print("refine outputs until they meet your criteria.")
    print("Note: The custom node demonstrates integrating your own code into workflows.")


if __name__ == "__main__":
    asyncio.run(main())
