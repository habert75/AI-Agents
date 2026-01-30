"""
Handoff with Message Filtering

Demonstrates how to filter conversation history when handing off between agents.
This is useful when you want to control what context is passed to the next agent.

Pattern:
    Agent 1 (with tools) -> [Filter Context] -> Agent 2 (specialized)

Use Case:
    Multi-step conversation where later agents don't need full history, or where
    you want to remove sensitive information or irrelevant tool calls before handoff.

Documentation: https://openai.github.io/openai-agents-python/ref/handoffs/
GitHub Example: https://github.com/openai/openai-agents-python/blob/main/examples/handoffs/message_filter.py
"""

import asyncio
import json
from agents import Agent, HandoffInputData, Runner, function_tool, handoff, trace
from agents.extensions import handoff_filters
from dotenv import load_dotenv

load_dotenv()


# Sample tools for the first agent
@function_tool
def get_customer_data(customer_id: str) -> str:
    """Retrieve customer data from database.

    Args:
        customer_id: The customer ID

    Returns:
        Customer information (contains sensitive data)
    """
    return json.dumps({
        "customer_id": customer_id,
        "name": "John Doe",
        "email": "john@example.com",
        "ssn": "***-**-1234",  # Sensitive!
        "credit_card": "**** **** **** 5678",  # Sensitive!
        "address": "123 Main St, New York, NY"
    })


@function_tool
def verify_identity(customer_id: str, last_four_ssn: str) -> bool:
    """Verify customer identity.

    Args:
        customer_id: The customer ID
        last_four_ssn: Last 4 digits of SSN

    Returns:
        True if verified, False otherwise
    """
    return last_four_ssn == "1234"


# Custom message filter that removes sensitive tool calls
def privacy_filter(handoff_data: HandoffInputData) -> HandoffInputData:
    """
    Filter out sensitive tool calls and data before handing off.
    This ensures the receiving agent doesn't see sensitive customer data.
    """
    print("\n[FILTER] Applying privacy filter before handoff...")

    # Remove all tool-related messages using built-in filter
    filtered_data = handoff_filters.remove_all_tools(handoff_data)

    # Keep only the last 2 messages from history (current user message and context)
    history = filtered_data.input_history
    if isinstance(history, tuple) and len(history) > 2:
        history = history[-2:]

    print(f"[FILTER] Reduced history from {len(handoff_data.input_history)} to {len(history)} messages")
    print("[FILTER] Removed all tool calls and sensitive data\n")

    return HandoffInputData(
        input_history=history,
        pre_handoff_items=tuple(filtered_data.pre_handoff_items),
        new_items=tuple(filtered_data.new_items),
    )


# Alternative: Keep only user messages
def user_messages_only_filter(handoff_data: HandoffInputData) -> HandoffInputData:
    """
    Keep only user messages, removing all assistant and tool messages.
    """
    print("\n[FILTER] Keeping only user messages...")

    filtered_history = []
    for msg in handoff_data.input_history:
        if isinstance(msg, dict) and msg.get("role") == "user":
            filtered_history.append(msg)

    print(f"[FILTER] Kept {len(filtered_history)} user messages\n")

    return HandoffInputData(
        input_history=tuple(filtered_history),
        pre_handoff_items=tuple(handoff_data.pre_handoff_items),
        new_items=tuple(handoff_data.new_items),
    )


async def main():
    print("=== Handoff with Message Filtering ===\n")

    # Agent 1: Has access to sensitive customer data
    verification_agent = Agent(
        name="Verification Agent",
        instructions=(
            "You verify customer identity and retrieve their information. "
            "You have access to sensitive customer data including SSN and credit cards. "
            "After verification, you can handoff to the Support Agent for assistance. "
            "Be extremely concise."
        ),
        tools=[get_customer_data, verify_identity],
    )

    # Agent 2: Should NOT see sensitive data
    support_agent = Agent(
        name="Support Agent",
        instructions=(
            "You are a customer support agent. Help customers with their questions. "
            "You should NOT have access to sensitive data like full SSN or credit cards. "
            "Be helpful and concise."
        ),
        handoff_description="A support agent for general customer assistance (no access to sensitive data).",
    )

    # Agent with handoff that filters sensitive data
    secure_verification_agent = Agent(
        name="Secure Verification Agent",
        instructions=(
            "You verify customer identity. After verification, handoff to Support Agent. "
            "When you handoff, the sensitive data will be filtered out for security. "
            "Be extremely concise."
        ),
        tools=[get_customer_data, verify_identity],
        handoffs=[handoff(support_agent, input_filter=privacy_filter)],
    )

    print("=" * 70)
    print("Scenario 1: WITHOUT Message Filtering")
    print("=" * 70)
    print("(Support agent will see ALL messages including sensitive tool calls)\n")

    with trace("Without Filtering"):
        # Step 1: Verify customer
        result = await Runner.run(
            verification_agent,
            input="Please verify customer ID CUST-001 with last four SSN digits 1234"
        )
        print("Step 1 - Verification:", result.final_output)

        # Step 2: Create a simple verification agent with unfiltered handoff
        verification_with_handoff = Agent(
            name="Verification Agent",
            instructions=verification_agent.instructions,
            tools=verification_agent.tools,
            handoffs=[support_agent],  # NO FILTER - will pass everything
        )

        # Continue conversation with handoff
        result = await Runner.run(
            verification_with_handoff,
            input=result.to_input_list() + [{
                "content": "Great! Now can you help me update my email address?",
                "role": "user"
            }]
        )
        print("\nStep 2 - After Handoff:", result.final_output)
        print("\n[WARNING] Support agent received full conversation including sensitive data!")

    print("\n\n" + "=" * 70)
    print("Scenario 2: WITH Message Filtering")
    print("=" * 70)
    print("(Support agent will only see filtered, non-sensitive context)\n")

    with trace("With Filtering"):
        # Step 1: Verify customer
        result = await Runner.run(
            secure_verification_agent,
            input="Please verify customer ID CUST-001 with last four SSN digits 1234"
        )
        print("Step 1 - Verification:", result.final_output)

        # Step 2: Continue with filtered handoff
        result = await Runner.run(
            secure_verification_agent,
            input=result.to_input_list() + [{
                "content": "Great! Now can you help me update my email address?",
                "role": "user"
            }]
        )
        print("\nStep 2 - After Filtered Handoff:", result.final_output)
        print("\n[SUCCESS] Support agent only received filtered context!")

    print("\n\n" + "=" * 70)
    print("Message Filtering Pattern Completed!")
    print("\nKey Concepts:")
    print("✓ Input Filters: Control what context is passed during handoffs")
    print("✓ Privacy Protection: Filter sensitive data before delegating")
    print("✓ Context Reduction: Remove unnecessary history for cleaner handoffs")
    print("✓ Built-in Filters: Use handoff_filters.remove_all_tools()")

    print("\nCommon Filter Use Cases:")
    print("1. Remove sensitive data (SSN, credit cards, passwords)")
    print("2. Remove tool calls that aren't relevant to next agent")
    print("3. Reduce conversation history to save tokens")
    print("4. Keep only specific message types (e.g., user messages only)")

    print("\nHow to create custom filters:")
    print("1. Define a function that takes HandoffInputData")
    print("2. Modify input_history, pre_handoff_items, or new_items")
    print("3. Return new HandoffInputData with filtered content")
    print("4. Pass filter to handoff() using input_filter parameter")


if __name__ == "__main__":
    asyncio.run(main())
