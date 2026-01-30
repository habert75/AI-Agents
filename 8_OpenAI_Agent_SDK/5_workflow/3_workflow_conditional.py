"""
Workflow Example: Conditional (IF) Logic

Demonstrates a workflow with conditional branching based on agent output.
Uses structured output (Pydantic) to make decisions.

Pattern:
                      ┌─> Path A (if condition met)
    Input -> Agent -> ┤
                      └─> Path B (if condition not met)

Use Case:
    Content moderation: Check content safety, then either approve or escalate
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


# Structured output for conditional logic
class SafetyCheck(BaseModel):
    """Safety check result with structured fields."""

    is_safe: bool
    confidence: float  # 0.0 to 1.0
    reason: str


class ProcessingDecision(BaseModel):
    """Decision on how to process the content."""

    action: str  # "approve", "review", or "reject"
    explanation: str


async def main():
    print("=== Conditional Workflow Example ===\n")

    # Agent that checks safety with structured output
    safety_checker = Agent(
        name="Safety Checker",
        instructions=(
            "You are a content safety checker. Analyze the content for potential "
            "safety issues (hate speech, violence, harmful content). "
            "Provide a safety assessment with your confidence level."
        ),
        output_type=SafetyCheck,
    )

    # Agent for human review escalation
    human_reviewer = Agent(
        name="Human Reviewer",
        instructions=(
            "You are a human reviewer. Given flagged content, decide whether to "
            "approve it, request more review, or reject it. Explain your decision."
        ),
        output_type=ProcessingDecision,
    )

    # Agent for automatic approval
    auto_approver = Agent(
        name="Auto Approver",
        instructions=(
            "You are an auto-approval agent. Given safe content, confirm approval "
            "and provide brief reasoning."
        ),
        output_type=ProcessingDecision,
    )

    # Test with different content samples
    test_contents = [
        "Check out this amazing recipe for chocolate chip cookies! Easy and delicious.",
        "This product is terrible and the company should be ashamed of themselves!",
    ]

    for idx, content in enumerate(test_contents, 1):
        print(f"\n{'=' * 70}")
        print(f"Test Case {idx}: {content[:50]}...")
        print("=" * 70)

        with trace(f"Conditional Workflow - Test {idx}"):
            # Step 1: Safety check
            print("\nStep 1: Safety Check")
            print("-" * 70)
            safety_result = await Runner.run(
                starting_agent=safety_checker,
                input=f"Check this content for safety:\n{content}",
            )

            safety_check: SafetyCheck = safety_result.final_output
            print(f"Is Safe: {safety_check.is_safe}")
            print(f"Confidence: {safety_check.confidence:.2f}")
            print(f"Reason: {safety_check.reason}")

            # Step 2: Conditional branching based on safety check
            print("\nStep 2: Conditional Processing")
            print("-" * 70)

            if safety_check.is_safe and safety_check.confidence > 0.8:
                # HIGH CONFIDENCE SAFE -> Auto-approve
                print("✓ Condition: Safe + High Confidence -> Auto-approve path")
                decision_result = await Runner.run(
                    starting_agent=auto_approver,
                    input=f"Auto-approve this safe content:\n{content}",
                )
            else:
                # UNSAFE OR LOW CONFIDENCE -> Human review
                print("⚠ Condition: Unsafe or Low Confidence -> Human review path")
                decision_result = await Runner.run(
                    starting_agent=human_reviewer,
                    input=f"Review this flagged content:\n{content}\n\nSafety Report: {safety_check.reason}",
                )

            decision: ProcessingDecision = decision_result.final_output
            print(f"\nDecision: {decision.action.upper()}")
            print(f"Explanation: {decision.explanation}")

            # Step 3: Custom Enhancement Node
            print("\nStep 3: Custom Enhancement Node")
            print("-" * 70)
            enhanced_output = custom_enhancement_node(decision.explanation)
            print(f"Custom Node Output:\n{enhanced_output}")

    print("\n" + "=" * 70)
    print("Conditional workflow completed!")
    print("\nKey Concept: Use Pydantic models for structured output,")
    print("then branch workflow logic based on field values.")
    print("Note: The custom node demonstrates integrating your own code into workflows.")


if __name__ == "__main__":
    asyncio.run(main())
