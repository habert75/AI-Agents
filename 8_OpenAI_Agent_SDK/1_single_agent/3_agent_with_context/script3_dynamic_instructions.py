# Agent/LLM Context with Dynamic Instructions
# Documentation: https://openai.github.io/openai-agents-python/context/

import asyncio
from dataclasses import dataclass
from datetime import datetime
from agents import Agent, RunContextWrapper, Runner, function_tool
from dotenv import load_dotenv

load_dotenv()


# Context object for dynamic instructions
@dataclass
class UserContext:
    """Context that will be used to generate dynamic instructions."""

    name: str
    role: str
    access_level: int
    current_date: str


# Tools for the agent
@function_tool
async def get_system_status(wrapper: RunContextWrapper[UserContext]) -> str:
    """Get system status. Only accessible by users with access level 2 or higher."""
    if wrapper.context.access_level < 2:
        return "Access denied: insufficient permissions"
    return (
        f"System Status: All systems operational as of {wrapper.context.current_date}"
    )


@function_tool
async def get_admin_info(wrapper: RunContextWrapper[UserContext]) -> str:
    """Get admin information. Only accessible by administrators."""
    if wrapper.context.access_level < 3:
        return "Access denied: administrator access required"
    return "Admin Panel: 5 users online, 3 pending tasks, system health: 98%"


@function_tool
async def get_user_profile(wrapper: RunContextWrapper[UserContext]) -> str:
    """Get user profile information."""
    return f"User: {wrapper.context.name}, Role: {wrapper.context.role}, Access Level: {wrapper.context.access_level}"


async def main():
    print("=== Dynamic Instructions (Agent/LLM Context) ===\n")

    # Example 1: Regular user with dynamic instructions
    print("Example 1: Regular User\n")

    user_context = UserContext(
        name="Alice",
        role="User",
        access_level=1,
        current_date=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    )

    # Dynamic instructions using a function
    def create_instructions(ctx: RunContextWrapper[UserContext]) -> str:
        """Generate instructions based on context.

        This function is called when the agent runs, and the returned
        string becomes part of the system prompt that the LLM sees.
        """
        return f"""You are a helpful assistant.

Current user information:
- Name: {ctx.context.name}
- Role: {ctx.context.role}
- Access Level: {ctx.context.access_level}
- Current Date: {ctx.context.current_date}

Important: Always be aware of the user's access level when using tools.
Be polite and helpful, addressing the user by name when appropriate.
"""

    agent = Agent[UserContext](
        name="Dynamic Assistant",
        instructions=create_instructions,  # Function instead of string!
        tools=[get_system_status, get_admin_info, get_user_profile],
    )

    result1 = await Runner.run(
        starting_agent=agent,
        input="What is my profile and can I check the system status?",
        context=user_context,
    )
    print(f"Result: {result1.final_output}\n")

    # Example 2: Manager with higher access
    print("Example 2: Manager with Higher Access\n")

    manager_context = UserContext(
        name="Bob",
        role="Manager",
        access_level=2,
        current_date=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    )

    result2 = await Runner.run(
        starting_agent=agent,
        input="Check the system status please",
        context=manager_context,
    )
    print(f"Result: {result2.final_output}\n")

    # Example 3: Administrator with full access
    print("Example 3: Administrator with Full Access\n")

    admin_context = UserContext(
        name="Carol",
        role="Administrator",
        access_level=3,
        current_date=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    )

    result3 = await Runner.run(
        starting_agent=agent,
        input="Show me the admin panel and system status",
        context=admin_context,
    )
    print(f"Result: {result3.final_output}\n")

    # Example 4: Static instructions with dynamic input
    print("Example 4: Static Instructions with Dynamic Input\n")

    simple_agent = Agent(
        name="Simple Assistant",
        instructions="You are a helpful assistant that responds to user queries.",
    )

    # Context can be injected via the input instead of instructions
    dynamic_input = f"[User: {admin_context.name}, Role: {admin_context.role}] What can you help me with today?"

    result4 = await Runner.run(
        starting_agent=simple_agent,
        input=dynamic_input,
    )
    print(f"Result: {result4.final_output}\n")

    print("=== Agent/LLM Context Strategies ===")
    print("✓ Dynamic instructions via functions")
    print("✓ Context-aware system prompts")
    print("✓ Role-based access control")
    print("✓ Personalization (user name, preferences)")
    print("✓ Temporal context (current date/time)")
    print("✓ Dynamic input injection")
    print("\nNote: This context IS sent to the LLM as part of the prompt")
    print("Use dynamic instructions for: permissions, personalization, date/time")
    print("Use tools for: on-demand data fetching")


if __name__ == "__main__":
    asyncio.run(main())
