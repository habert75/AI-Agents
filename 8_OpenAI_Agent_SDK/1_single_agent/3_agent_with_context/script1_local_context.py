# Local Context with RunContextWrapper
# Documentation: https://openai.github.io/openai-agents-python/context/

import asyncio
from dataclasses import dataclass
from agents import Agent, RunContextWrapper, Runner, function_tool
from dotenv import load_dotenv

load_dotenv()


# Define a context object using dataclass
@dataclass
class UserInfo:
    """Context object containing user information.

    This context is NOT sent to the LLM - it's purely local state
    that tools and hooks can access.
    """

    name: str
    uid: int
    preferences: dict


# Tool that uses the context
@function_tool
async def fetch_user_age(wrapper: RunContextWrapper[UserInfo]) -> str:
    """Fetch the age of the user. Call this function to get user's age information."""
    # Access the context object via wrapper.context
    return (
        f"The user {wrapper.context.name} (ID: {wrapper.context.uid}) is 47 years old"
    )


@function_tool
async def get_user_preferences(wrapper: RunContextWrapper[UserInfo]) -> str:
    """Get the user's preferences."""
    prefs = wrapper.context.preferences
    pref_str = ", ".join([f"{k}: {v}" for k, v in prefs.items()])
    return f"User preferences for {wrapper.context.name}: {pref_str}"


@function_tool
async def update_user_preference(
    wrapper: RunContextWrapper[UserInfo], key: str, value: str
) -> str:
    """Update a user preference."""
    # We can modify the context object
    wrapper.context.preferences[key] = value
    return f"Updated {key} to {value} for user {wrapper.context.name}"


async def main():
    print("=== Local Context with RunContextWrapper ===\n")

    # Create context object
    user_info = UserInfo(
        name="John",
        uid=123,
        preferences={"theme": "dark", "language": "en", "notifications": "enabled"},
    )

    # Create agent with type annotation for the context
    # The Agent[UserInfo] ensures type safety
    agent = Agent[UserInfo](
        name="Context Assistant",
        instructions="You are a helpful assistant that can access and manage user information.",
        tools=[fetch_user_age, get_user_preferences, update_user_preference],
    )

    print("Example 1: Accessing user age from context")
    result1 = await Runner.run(
        starting_agent=agent,
        input="What is the age of the user?",
        context=user_info,
    )
    print(f"Result: {result1.final_output}\n")

    print("Example 2: Getting user preferences from context")
    result2 = await Runner.run(
        starting_agent=agent,
        input="What are my preferences?",
        context=user_info,
    )
    print(f"Result: {result2.final_output}\n")

    print("Example 3: Updating context")
    result3 = await Runner.run(
        starting_agent=agent,
        input="Change my theme preference to light",
        context=user_info,
    )
    print(f"Result: {result3.final_output}\n")

    # Verify the context was updated
    print(f"Updated preferences: {user_info.preferences}\n")

    print("Example 4: Using updated context in new run")
    result4 = await Runner.run(
        starting_agent=agent,
        input="What's my current theme setting?",
        context=user_info,
    )
    print(f"Result: {result4.final_output}\n")

    print("=== Local Context Benefits ===")
    print("✓ Type-safe context with dataclasses")
    print("✓ Context NOT sent to LLM (local only)")
    print("✓ Shared state across tools and hooks")
    print("✓ Can store dependencies (loggers, DB clients, etc.)")
    print("✓ Mutable - can be updated during execution")
    print("✓ Type checking with Agent[T] generic")


if __name__ == "__main__":
    asyncio.run(main())
