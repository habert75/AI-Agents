"""
Conditional Handoff Example

Demonstrates how to enable/disable handoffs dynamically based on conditions.
This allows you to control when certain handoffs are available.

Pattern:
    Agent with Conditional Handoffs
         ├─> handoff to Agent A (if condition X is true)
         ├─> handoff to Agent B (if condition Y is true)
         └─> handoff to Agent C (always available)

Use Case:
    - Business hours support (handoff to human only during business hours)
    - Escalation based on user tier (premium users get priority handoff)
    - Feature flags (enable/disable certain agent handoffs)

Documentation: https://openai.github.io/openai-agents-python/ref/handoffs/
"""

import asyncio
from datetime import datetime
from agents import Agent, Runner, function_tool, handoff, trace
from dotenv import load_dotenv

load_dotenv()


# Mock user database
USERS = {
    "user-premium-123": {"name": "Alice", "tier": "premium"},
    "user-basic-456": {"name": "Bob", "tier": "basic"},
    "user-premium-789": {"name": "Charlie", "tier": "premium"},
}

# Mock business hours check
def is_business_hours() -> bool:
    """Check if current time is during business hours (9 AM - 5 PM EST)."""
    current_hour = datetime.now().hour
    return 9 <= current_hour < 17


# Mock feature flag system
FEATURE_FLAGS = {
    "enable_ai_specialist": True,
    "enable_human_handoff": True,
    "enable_premium_support": True,
}


@function_tool
def get_user_tier(user_id: str) -> str:
    """Get user's subscription tier.

    Args:
        user_id: User ID

    Returns:
        User tier (premium or basic)
    """
    user = USERS.get(user_id, {"tier": "basic"})
    return user["tier"]


async def main():
    print("=== Conditional Handoff Pattern ===\n")

    # Specialized agents
    ai_specialist_agent = Agent(
        name="AI Specialist",
        instructions="You are an AI technology specialist. Help with AI-related questions.",
    )

    premium_support_agent = Agent(
        name="Premium Support Agent",
        instructions="You provide premium priority support with detailed assistance.",
        handoff_description="Premium support agent (only for premium tier users)",
    )

    human_agent = Agent(
        name="Human Agent",
        instructions="You are a human support representative for complex issues.",
        handoff_description="Human support agent (only during business hours)",
    )

    basic_support_agent = Agent(
        name="Basic Support Agent",
        instructions="You provide standard support for basic tier users.",
        handoff_description="Basic support agent (for all users)",
    )

    # Create conditional handoffs
    def can_handoff_to_premium(context) -> bool:
        """Only allow premium handoff for premium tier users."""
        result = FEATURE_FLAGS.get("enable_premium_support", False)
        print(f"[CONDITION] Premium support enabled: {result}")
        return result

    def can_handoff_to_human(context) -> bool:
        """Only allow human handoff during business hours."""
        is_enabled = FEATURE_FLAGS.get("enable_human_handoff", False)
        is_hours = is_business_hours()
        result = is_enabled and is_hours
        print(f"[CONDITION] Human handoff enabled: {is_enabled}, Business hours: {is_hours}, Result: {result}")
        return result

    def can_handoff_to_ai_specialist(context) -> bool:
        """AI specialist handoff controlled by feature flag."""
        result = FEATURE_FLAGS.get("enable_ai_specialist", False)
        print(f"[CONDITION] AI specialist enabled: {result}")
        return result

    # Main router agent with conditional handoffs
    router_agent = Agent(
        name="Router Agent",
        instructions=(
            "You are a support router. Direct users to the appropriate support agent:\n"
            "- Premium users can access Premium Support Agent\n"
            "- Human Agent is only available during business hours\n"
            "- AI Specialist for AI-related questions (if available)\n"
            "- Basic Support Agent is always available\n"
            "Check what handoffs are available and route accordingly. "
            "If a handoff is not available, explain why to the user."
        ),
        tools=[get_user_tier],
        handoffs=[
            handoff(premium_support_agent, is_enabled=can_handoff_to_premium),
            handoff(human_agent, is_enabled=can_handoff_to_human),
            handoff(ai_specialist_agent, is_enabled=can_handoff_to_ai_specialist),
            basic_support_agent,  # Always available (no condition)
        ],
    )

    # Test scenarios
    print("=" * 70)
    print("Scenario 1: Premium User During Business Hours")
    print("=" * 70)

    with trace("Premium User - Business Hours"):
        result = await Runner.run(
            router_agent,
            input=(
                "Hi, I'm user-premium-123 and I need help with a complex billing issue. "
                "I'd like to speak with someone who can help me immediately."
            )
        )
        print("\nResult:", result.final_output)

    print("\n\n" + "=" * 70)
    print("Scenario 2: Basic User Requesting Premium Support")
    print("=" * 70)

    with trace("Basic User - Premium Request"):
        result = await Runner.run(
            router_agent,
            input=(
                "Hi, I'm user-basic-456. I have an urgent issue and need premium support. "
                "Can you escalate me?"
            )
        )
        print("\nResult:", result.final_output)

    print("\n\n" + "=" * 70)
    print("Scenario 3: AI Specialist Request")
    print("=" * 70)

    with trace("AI Specialist Request"):
        result = await Runner.run(
            router_agent,
            input=(
                "I have questions about training AI models. "
                "Can you connect me with an AI specialist?"
            )
        )
        print("\nResult:", result.final_output)

    print("\n\n" + "=" * 70)
    print("Scenario 4: Feature Flag Disabled")
    print("=" * 70)

    # Disable AI specialist
    FEATURE_FLAGS["enable_ai_specialist"] = False
    print("\n[CONFIG] Disabling AI specialist via feature flag...\n")

    with trace("Feature Flag Disabled"):
        result = await Runner.run(
            router_agent,
            input=(
                "I need help with AI model training. "
                "Can I speak with an AI specialist?"
            )
        )
        print("\nResult:", result.final_output)

    print("\n\n" + "=" * 70)
    print("Conditional Handoff Pattern Completed!")
    print("\nKey Concepts:")
    print("✓ is_enabled: Control handoff availability with boolean or callable")
    print("✓ Dynamic Conditions: Enable/disable based on runtime state")
    print("✓ Business Logic: Implement tier-based, time-based, or feature-flag routing")
    print("✓ Graceful Degradation: Router can explain when handoffs aren't available")

    print("\nCommon Conditional Handoff Use Cases:")
    print("1. Business Hours: Only connect to humans during working hours")
    print("2. User Tiers: Premium users get priority/specialized support")
    print("3. Feature Flags: Enable/disable agent handoffs without deployment")
    print("4. Load Balancing: Disable handoffs when agents are at capacity")
    print("5. A/B Testing: Route different user segments to different agents")

    print("\nHow to create conditional handoffs:")
    print("1. Define a function that returns bool (or use lambda)")
    print("2. Function receives context about the handoff")
    print("3. Return True to enable, False to disable")
    print("4. Pass to handoff() using is_enabled parameter")


if __name__ == "__main__":
    asyncio.run(main())
