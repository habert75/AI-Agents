"""
Multi-Agent Pattern: Supervisor (Routing with Handoffs)

Demonstrates a supervisor pattern where a triage agent routes requests
to specialized agents using handoffs. Specialists can hand back to supervisor
for further routing.

Pattern:
    Triage/Supervisor Agent
         ├─> hands off to Specialist 1
         ├─> hands off to Specialist 2
         └─> hands off to Specialist 3
              ↓
         (can hand back to supervisor)

Use Case:
    Customer service: Triage routes to billing, technical support, or sales agents
"""

import asyncio
from agents import Agent, Runner, trace
from dotenv import load_dotenv

load_dotenv()


async def main():
    print("=== Supervisor Pattern: Routing with Handoffs ===\n")

    # Specialized agents
    billing_agent = Agent(
        name="Billing Specialist",
        instructions=(
            "You are a billing specialist. Handle questions about invoices, "
            "payments, refunds, and pricing. If the question is not about billing, "
            "hand back to the Triage Agent. Be helpful and concise."
        ),
    )

    technical_agent = Agent(
        name="Technical Support",
        instructions=(
            "You are a technical support specialist. Handle questions about product "
            "features, troubleshooting, bugs, and technical issues. If the question is "
            "not technical, hand back to the Triage Agent. Be helpful and concise."
        ),
    )

    sales_agent = Agent(
        name="Sales Agent",
        instructions=(
            "You are a sales specialist. Handle questions about product features, "
            "demos, trials, and purchasing. If the question is not about sales, "
            "hand back to the Triage Agent. Be helpful and concise."
        ),
    )

    # Supervisor/Triage agent with handoffs to specialists
    triage_agent = Agent(
        name="Triage Agent",
        instructions=(
            "You are a customer service triage agent. Analyze the customer's question "
            "and route it to the appropriate specialist:\n"
            "- Billing Specialist: for billing, invoices, payments, refunds\n"
            "- Technical Support: for bugs, technical issues, troubleshooting\n"
            "- Sales Agent: for product info, demos, purchasing\n\n"
            "Hand off to the appropriate specialist immediately. Be brief."
        ),
        handoffs=[billing_agent, technical_agent, sales_agent],
    )

    # Enable bidirectional handoffs (specialists can hand back to triage)
    billing_agent.handoffs.append(triage_agent)
    technical_agent.handoffs.append(triage_agent)
    sales_agent.handoffs.append(triage_agent)

    # Test cases for different routing scenarios
    test_cases = [
        "I haven't received my invoice from last month. Can you help?",
        "The app keeps crashing when I try to upload files. How do I fix this?",
        "I'm interested in the enterprise plan. Can you tell me about the features?",
        "I need help with both my bill and a technical issue with login.",
    ]

    for idx, customer_query in enumerate(test_cases, 1):
        print(f"\n{'=' * 70}")
        print(f"Customer Query {idx}:")
        print(f"{customer_query}")
        print("=" * 70)

        with trace(f"Supervisor Pattern - Query {idx}"):
            result = await Runner.run(starting_agent=triage_agent, input=customer_query)

            # Show which agent handled the request
            handling_agent = (
                result.last_agent.name if result.last_agent else "Unknown Agent"
            )
            print(f"\nHandled by: {handling_agent}")
            print(f"\nResponse:\n{result.final_output}")

            # Show if handoff occurred
            if result.last_agent != triage_agent:
                print(
                    f"\nNote: Triage handed off to {result.last_agent.name}"
                )

    print("\n" + "=" * 70)
    print("Supervisor pattern completed!")
    print("\nKey Benefits:")
    print("✓ Intelligent routing: Triage decides the best specialist")
    print("✓ Bidirectional: Specialists can hand back if needed")
    print("✓ Stateful: Maintains context across handoffs")
    print("✓ Extensible: Easy to add new specialist agents")

    print("\nHow it works:")
    print("1. Customer query goes to Triage Agent (supervisor)")
    print("2. Triage analyzes the query and hands off to appropriate specialist")
    print("3. Specialist handles the request")
    print("4. If needed, specialist can hand back to Triage for re-routing")
    print("5. Final response comes from the specialist agent")

    print("\nHandoff mechanism:")
    print("- Agent.handoffs = [...] defines available handoff targets")
    print("- LLM decides when to hand off (built-in handoff tool)")
    print("- result.last_agent shows which agent last responded")


if __name__ == "__main__":
    asyncio.run(main())
