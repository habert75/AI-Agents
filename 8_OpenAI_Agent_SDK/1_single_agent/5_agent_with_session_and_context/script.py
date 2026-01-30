"""
Session + Context: The Perfect Combination
===========================================

This example demonstrates how SESSION and CONTEXT complement each other:

SESSION (RedisSession):
- Stores conversation history (messages between user and agent)
- Persists across runs - enables multi-turn conversations
- Shared across multiple agent instances
- Sent to the LLM to maintain conversation continuity
- Think: "What did we TALK about?"

CONTEXT (Local State):
- Stores application state, user metadata, dependencies
- NOT sent to the LLM - purely local/server-side
- Enables tools to access databases, APIs, user info
- Mutable during execution
- Think: "Who is the user? What resources do we have?"

THE SYNERGY:
- Session remembers the conversation flow
- Context provides the business logic and user-specific data
- Together they enable stateful, personalized, multi-turn interactions

REAL-WORLD SCENARIO:
A customer support agent for an e-commerce platform where:
- Session: Remembers what the customer asked about (conversation history)
- Context: Has access to user's order history, preferences, and database connections
"""

import asyncio
from dataclasses import dataclass, field
from datetime import datetime
from typing import Annotated
from agents import Agent, Runner, function_tool
from agents.tool_context import ToolContext
from agents.extensions.memory import RedisSession


# ============================================================================
# CONTEXT: Application State (NOT sent to LLM)
# ============================================================================

@dataclass
class CustomerSupportContext:
    """
    Local context containing user data and application resources.
    This is NOT sent to the LLM - it's purely server-side state.
    """
    # User identification
    user_id: str
    user_name: str
    user_tier: str  # "bronze", "silver", "gold"

    # User's order history (simulated database)
    order_history: list[dict] = field(default_factory=list)

    # User preferences (modifiable during conversation)
    preferences: dict = field(default_factory=dict)

    # Analytics tracking
    tools_used: list[str] = field(default_factory=list)
    interaction_count: int = 0

    # Business logic state
    discount_applied: bool = False
    escalated_to_human: bool = False


# ============================================================================
# TOOLS: Using ToolContext to access local state
# ============================================================================

@function_tool
def get_order_history(
    ctx: ToolContext[CustomerSupportContext]
) -> str:
    """Get the customer's order history."""
    # Track tool usage in context
    ctx.context.tools_used.append(ctx.tool_name)
    ctx.context.interaction_count += 1

    orders = ctx.context.order_history
    if not orders:
        return f"No previous orders found for {ctx.context.user_name}."

    result = f"Order history for {ctx.context.user_name} ({ctx.context.user_tier} tier):\n"
    for order in orders:
        result += f"- Order #{order['id']}: {order['item']} (${order['price']}) - {order['status']}\n"

    return result


@function_tool
def check_order_status(
    ctx: ToolContext[CustomerSupportContext],
    order_id: Annotated[str, "The order ID to check"]
) -> str:
    """Check the status of a specific order."""
    ctx.context.tools_used.append(ctx.tool_name)
    ctx.context.interaction_count += 1

    # Search in user's order history (simulated DB lookup)
    for order in ctx.context.order_history:
        if order['id'] == order_id:
            return (
                f"Order #{order_id}:\n"
                f"- Item: {order['item']}\n"
                f"- Price: ${order['price']}\n"
                f"- Status: {order['status']}\n"
                f"- Ordered: {order['date']}"
            )

    return f"Order #{order_id} not found for user {ctx.context.user_name}."


@function_tool
def apply_discount(
    ctx: ToolContext[CustomerSupportContext],
    discount_percent: Annotated[int, "Discount percentage to apply (0-100)"]
) -> str:
    """Apply a discount for the customer based on their tier."""
    ctx.context.tools_used.append(ctx.tool_name)
    ctx.context.interaction_count += 1

    # Business logic based on user tier
    max_discount = {
        "bronze": 10,
        "silver": 20,
        "gold": 30
    }

    tier = ctx.context.user_tier
    max_allowed = max_discount.get(tier, 0)

    if discount_percent > max_allowed:
        return (
            f"Sorry, {ctx.context.user_name}, your {tier} tier allows "
            f"a maximum discount of {max_allowed}%. "
            f"Consider upgrading to access higher discounts!"
        )

    # Apply discount (modify context)
    ctx.context.discount_applied = True
    ctx.context.preferences['last_discount'] = discount_percent

    return (
        f"✓ Applied {discount_percent}% discount for {ctx.context.user_name} "
        f"({tier} tier member). Discount code: SAVE{discount_percent}"
    )


@function_tool
def update_preference(
    ctx: ToolContext[CustomerSupportContext],
    key: Annotated[str, "Preference key to update"],
    value: Annotated[str, "New value for the preference"]
) -> str:
    """Update a user preference."""
    ctx.context.tools_used.append(ctx.tool_name)
    ctx.context.interaction_count += 1

    # Modify context
    ctx.context.preferences[key] = value
    return f"Updated preference '{key}' to '{value}' for {ctx.context.user_name}."


@function_tool
def get_support_stats(
    ctx: ToolContext[CustomerSupportContext]
) -> str:
    """Get statistics about the current support session."""
    ctx.context.tools_used.append(ctx.tool_name)
    ctx.context.interaction_count += 1

    tools_summary = ", ".join(set(ctx.context.tools_used)) if ctx.context.tools_used else "none"

    return (
        f"Support Session Statistics:\n"
        f"- User: {ctx.context.user_name} (ID: {ctx.context.user_id})\n"
        f"- Tier: {ctx.context.user_tier}\n"
        f"- Interactions: {ctx.context.interaction_count}\n"
        f"- Tools used: {tools_summary}\n"
        f"- Discount applied: {ctx.context.discount_applied}\n"
        f"- Current preferences: {ctx.context.preferences}"
    )


@function_tool
def escalate_to_human(
    ctx: ToolContext[CustomerSupportContext],
    reason: Annotated[str, "Reason for escalation"]
) -> str:
    """Escalate the conversation to a human agent."""
    ctx.context.tools_used.append(ctx.tool_name)
    ctx.context.interaction_count += 1
    ctx.context.escalated_to_human = True

    return (
        f"Escalating {ctx.context.user_name} to human support.\n"
        f"Reason: {reason}\n"
        f"Ticket ID: TICKET-{ctx.context.user_id}-{datetime.now().strftime('%Y%m%d%H%M%S')}"
    )


# ============================================================================
# MAIN: Demonstrating Session + Context Synergy
# ============================================================================

async def main():
    print("=" * 80)
    print("SESSION + CONTEXT: THE PERFECT COMBINATION")
    print("=" * 80)
    print()

    # ========================================================================
    # Setup: Create Context (user-specific data)
    # ========================================================================
    print("📦 Setting up CONTEXT (local application state)...")
    customer_context = CustomerSupportContext(
        user_id="CUST-12345",
        user_name="Alice Johnson",
        user_tier="silver",
        order_history=[
            {
                "id": "ORD-001",
                "item": "Wireless Headphones",
                "price": 89.99,
                "status": "Delivered",
                "date": "2025-10-15"
            },
            {
                "id": "ORD-002",
                "item": "USB-C Cable",
                "price": 12.99,
                "status": "Shipped",
                "date": "2025-10-25"
            },
            {
                "id": "ORD-003",
                "item": "Laptop Stand",
                "price": 45.00,
                "status": "Processing",
                "date": "2025-10-28"
            }
        ],
        preferences={
            "communication_channel": "email",
            "language": "en"
        }
    )
    print(f"✓ Context created for: {customer_context.user_name} ({customer_context.user_tier} tier)")
    print(f"✓ Order history loaded: {len(customer_context.order_history)} orders")
    print()

    # ========================================================================
    # Setup: Create Session (conversation memory)
    # ========================================================================
    print("💾 Setting up SESSION (conversation memory via Redis)...")
    session_id = f"support_session_{customer_context.user_id}"

    try:
        session = RedisSession.from_url(
            session_id,
            url="redis://localhost:6379/0",
        )

        if not await session.ping():
            print("❌ Redis server is not available!")
            print("Please start Redis with: docker-compose up -d")
            return

        # Clear for demo purposes
        await session.clear_session()
        print(f"✓ Session created: {session_id}")
        print("✓ Redis connected - conversation history will persist!")
        print()

    except Exception as e:
        print(f"❌ Redis error: {e}")
        print("Please start Redis with: docker-compose up -d")
        return

    # ========================================================================
    # Create Agent with both Session and Context
    # ========================================================================
    agent = Agent[CustomerSupportContext](
        name="Support Agent",
        instructions="""You are a helpful customer support agent for an e-commerce platform.

Key behaviors:
- Be friendly and professional
- Use the customer's name when appropriate
- Check order history before making assumptions
- Consider the customer's tier when offering solutions
- Escalate complex issues to human agents when needed

Available tools:
- get_order_history: View all customer orders
- check_order_status: Check specific order status
- apply_discount: Offer discounts based on tier
- update_preference: Update customer preferences
- get_support_stats: View session statistics
- escalate_to_human: Escalate to human support
""",
        tools=[
            get_order_history,
            check_order_status,
            apply_discount,
            update_preference,
            get_support_stats,
            escalate_to_human
        ],
    )

    # ========================================================================
    # DEMONSTRATION: Multi-turn conversation with Session + Context
    # ========================================================================

    print("=" * 80)
    print("🎭 SCENARIO: Customer Support Conversation")
    print("=" * 80)
    print()

    # Turn 1: Initial inquiry
    print("👤 TURN 1: Customer asks about orders")
    print("-" * 80)
    user_input_1 = "Hi, I'd like to know about my recent orders."
    print(f"User: {user_input_1}")
    result1 = await Runner.run(
        starting_agent=agent,
        input=user_input_1,
        session=session,  # 📝 Session tracks conversation
        context=customer_context,  # 🗄️ Context provides user data
    )
    print(f"Agent: {result1.final_output}")
    print()

    # Turn 2: Ask about specific order (relies on session memory)
    print("👤 TURN 2: Customer asks about specific order (uses conversation memory)")
    print("-" * 80)
    user_input_2 = "What's the status of my laptop stand order?"
    print(f"User: {user_input_2}")
    print("💡 Notice: Agent must remember which orders were just discussed!")
    result2 = await Runner.run(
        starting_agent=agent,
        input=user_input_2,
        session=session,  # 📝 Session provides conversation context
        context=customer_context,  # 🗄️ Context provides order data
    )
    print(f"Agent: {result2.final_output}")
    print()

    # Turn 3: Request discount
    print("👤 TURN 3: Customer requests discount")
    print("-" * 80)
    user_input_3 = "Can I get a discount on my next purchase?"
    print(f"User: {user_input_3}")
    print("💡 Notice: Agent needs to check user tier (context) and apply business rules!")
    result3 = await Runner.run(
        starting_agent=agent,
        input=user_input_3,
        session=session,
        context=customer_context,
    )
    print(f"Agent: {result3.final_output}")
    print()

    # Turn 4: Update preferences
    print("👤 TURN 4: Customer updates preferences")
    print("-" * 80)
    user_input_4 = "Please change my communication preference to SMS."
    print(f"User: {user_input_4}")
    print("💡 Notice: Context will be modified during this interaction!")
    result4 = await Runner.run(
        starting_agent=agent,
        input=user_input_4,
        session=session,
        context=customer_context,
    )
    print(f"Agent: {result4.final_output}")
    print()

    # Turn 5: Ask about previous topics (tests session memory)
    print("👤 TURN 5: Customer references earlier conversation")
    print("-" * 80)
    user_input_5 = "How much was that discount code you gave me?"
    print(f"User: {user_input_5}")
    print("💡 Notice: Agent must remember the discount from Turn 3 (session memory)!")
    result5 = await Runner.run(
        starting_agent=agent,
        input=user_input_5,
        session=session,
        context=customer_context,
    )
    print(f"Agent: {result5.final_output}")
    print()

    # Turn 6: Get session statistics
    print("👤 TURN 6: Customer asks for session summary")
    print("-" * 80)
    user_input_6 = "Can you show me a summary of our conversation?"
    print(f"User: {user_input_6}")
    result6 = await Runner.run(
        starting_agent=agent,
        input=user_input_6,
        session=session,
        context=customer_context,
    )
    print(f"Agent: {result6.final_output}")
    print()

    # ========================================================================
    # ANALYSIS: Show how Session and Context worked together
    # ========================================================================

    print("=" * 80)
    print("📊 ANALYSIS: What Happened Behind the Scenes")
    print("=" * 80)
    print()

    print("📝 SESSION (Redis) stored:")
    all_messages = await session.get_items()
    print(f"   - Total messages in conversation: {len(all_messages)}")
    print(f"   - Messages persist across runs")
    print(f"   - LLM sees the conversation history")
    print()

    print("🗄️ CONTEXT (Local State) tracked:")
    print(f"   - User: {customer_context.user_name} (ID: {customer_context.user_id})")
    print(f"   - Tier: {customer_context.user_tier}")
    print(f"   - Orders: {len(customer_context.order_history)}")
    print(f"   - Tools used: {len(set(customer_context.tools_used))} unique tools")
    print(f"   - Interactions: {customer_context.interaction_count}")
    print(f"   - Discount applied: {customer_context.discount_applied}")
    print(f"   - Updated preferences: {customer_context.preferences}")
    print(f"   - NOT sent to LLM (local only)")
    print()

    print("=" * 80)
    print("💡 THE SYNERGY EXPLAINED")
    print("=" * 80)
    print()
    print("❓ HOW DO THEY FILL EACH OTHER'S GAPS?")
    print()
    print("1️⃣  SESSION provides: WHAT was said")
    print("   - Remembers user asked about 'laptop stand'")
    print("   - Remembers agent offered '20% discount'")
    print("   - Enables multi-turn conversation flow")
    print()
    print("2️⃣  CONTEXT provides: WHO the user is and WHAT resources are available")
    print("   - User tier (silver) determines max discount (20%)")
    print("   - Order history from database (3 orders)")
    print("   - Tracks business logic (discount_applied, escalated)")
    print()
    print("3️⃣  TOGETHER they enable:")
    print("   ✓ Natural conversation (session)")
    print("   ✓ Personalized responses (context)")
    print("   ✓ Business logic enforcement (context)")
    print("   ✓ State management across turns (both)")
    print("   ✓ Scalable, production-ready architecture")
    print()
    print("=" * 80)
    print("🎯 KEY INSIGHT")
    print("=" * 80)
    print()
    print("Without SESSION:")
    print("   - Agent forgets previous conversation")
    print("   - User must repeat information")
    print("   - No multi-turn context")
    print()
    print("Without CONTEXT:")
    print("   - No access to user data")
    print("   - No business logic")
    print("   - No database connections")
    print("   - Everything must go through LLM (expensive & slow)")
    print()
    print("With BOTH:")
    print("   - Natural, stateful conversations")
    print("   - Personalized with user data")
    print("   - Efficient (context not sent to LLM)")
    print("   - Scalable (Redis + local state)")
    print()

    # Clean up
    await session.close()
    print("✓ Session closed")


async def demonstrate_session_persistence():
    """
    Bonus: Demonstrate that session persists even after program restart.
    This shows the true power of Redis session storage.
    """
    print("\n" + "=" * 80)
    print("🔄 BONUS: Session Persistence Demo")
    print("=" * 80)
    print()
    print("This demonstrates that the conversation history persists in Redis.")
    print("The same session_id will retrieve the previous conversation!")
    print()

    # Reconnect to the same session
    session_id = "support_session_CUST-12345"
    session = RedisSession.from_url(session_id, url="redis://localhost:6379/0")

    if await session.ping():
        messages = await session.get_items()
        print(f"📝 Retrieved {len(messages)} messages from previous session")
        print("   (This works even if you restart the Python program!)")
        print()

        # Show last few messages
        print("Last 3 interactions:")
        for msg in messages[-6:]:
            role = msg.get("role", "unknown")
            content = msg.get("content", "")
            if isinstance(content, str):
                preview = content[:100] + "..." if len(content) > 100 else content
            else:
                preview = str(content)[:100]
            print(f"   {role}: {preview}")

        await session.close()
    else:
        print("❌ Redis not available")


if __name__ == "__main__":
    asyncio.run(main())
    asyncio.run(demonstrate_session_persistence())
