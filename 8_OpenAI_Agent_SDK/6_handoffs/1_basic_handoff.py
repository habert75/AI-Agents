"""
Basic Handoff Example

Demonstrates how to create a triage agent that hands off to specialized agents.
This is the most common handoff pattern - a router/triage agent delegates tasks
to domain-specific expert agents.

Pattern:
    Triage Agent
         ├─> handoff to Billing Agent
         ├─> handoff to Technical Agent
         └─> handoff to Account Agent

Use Case:
    Customer support system where a triage agent routes requests to specialized
    support agents based on the nature of the customer's issue.

Documentation: https://openai.github.io/openai-agents-python/ref/handoffs/
"""

import asyncio
from agents import Agent, Runner, trace, function_tool
from dotenv import load_dotenv

load_dotenv()


# Helper tools for specialized agents
@function_tool
def check_billing_status(account_id: str) -> str:
    """Check the billing status for an account.

    Args:
        account_id: The customer account ID

    Returns:
        Billing status information
    """
    return f"Account {account_id}: Current balance is $150. Next billing date: March 15, 2024."


@function_tool
def check_system_status(service: str) -> str:
    """Check if a service is operational.

    Args:
        service: The service name to check

    Returns:
        Service status
    """
    return f"Service '{service}' is operational. No outages reported."


@function_tool
def update_account_info(account_id: str, field: str, value: str) -> str:
    """Update account information.

    Args:
        account_id: The customer account ID
        field: Field to update (email, phone, address)
        value: New value

    Returns:
        Update confirmation
    """
    return f"Updated {field} to '{value}' for account {account_id}."


async def main():
    print("=== Basic Handoff Pattern: Triage to Specialized Agents ===\n")

    # Create specialized support agents
    billing_agent = Agent(
        name="Billing Agent",
        instructions=(
            "You are a billing specialist. Help customers with billing inquiries, "
            "payment issues, and account balances. Always be polite and clear. "
            "Use the check_billing_status tool to get account information."
        ),
        tools=[check_billing_status],
    )

    technical_agent = Agent(
        name="Technical Agent",
        instructions=(
            "You are a technical support specialist. Help customers with technical "
            "issues, service outages, and troubleshooting. Use the check_system_status "
            "tool to verify service status."
        ),
        tools=[check_system_status],
    )

    account_agent = Agent(
        name="Account Agent",
        instructions=(
            "You are an account management specialist. Help customers update their "
            "account information like email, phone, or address. Use the update_account_info "
            "tool to make changes."
        ),
        tools=[update_account_info],
    )

    # Create triage agent with handoffs to specialized agents
    triage_agent = Agent(
        name="Triage Agent",
        instructions=(
            "You are a customer support triage agent. Your role is to understand the "
            "customer's issue and route them to the appropriate specialist:\n"
            "- Billing questions -> handoff to Billing Agent\n"
            "- Technical issues -> handoff to Technical Agent\n"
            "- Account updates -> handoff to Account Agent\n"
            "Be friendly and let the customer know you're transferring them to a specialist."
        ),
        handoffs=[billing_agent, technical_agent, account_agent],
    )

    # Test different customer requests
    test_cases = [
        {
            "title": "Billing Question",
            "input": "Hi, I need to check my current balance and when my next bill is due. My account ID is ACC-12345.",
        },
        {
            "title": "Technical Issue",
            "input": "I'm having trouble accessing the email service. Is there an outage?",
        },
        {
            "title": "Account Update",
            "input": "I need to update my email address for account ACC-67890. The new email is newemail@example.com.",
        },
    ]

    for i, test_case in enumerate(test_cases, 1):
        print(f"\n{'=' * 70}")
        print(f"Test Case {i}: {test_case['title']}")
        print(f"{'=' * 70}")
        print(f"Customer: {test_case['input']}\n")
        print("-" * 70)

        with trace(f"Handoff Test Case {i}"):
            result = await Runner.run(
                starting_agent=triage_agent,
                input=test_case['input']
            )

            print("\nResult:")
            print(result.final_output)

    print("\n" + "=" * 70)
    print("Basic Handoff Pattern Completed!")
    print("\nKey Concepts:")
    print("✓ Handoffs: Agents delegate tasks to specialized agents")
    print("✓ Triage Pattern: One agent routes to multiple specialists")
    print("✓ Automatic Routing: Triage agent decides which specialist to use")
    print("✓ Context Preservation: Conversation history is maintained across handoffs")

    print("\nHow it works:")
    print("1. Customer contacts triage agent with their issue")
    print("2. Triage agent analyzes the request")
    print("3. Triage agent hands off to appropriate specialist")
    print("4. Specialist agent handles the request with their tools")
    print("5. Result is returned to customer")


if __name__ == "__main__":
    asyncio.run(main())
