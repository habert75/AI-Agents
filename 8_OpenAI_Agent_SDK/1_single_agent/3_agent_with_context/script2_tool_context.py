# Advanced: ToolContext with Metadata
# Documentation: https://openai.github.io/openai-agents-python/context/

import asyncio
from typing import Annotated
from pydantic import BaseModel, Field
from agents import Agent, Runner, function_tool
from agents.tool_context import ToolContext
from dotenv import load_dotenv

load_dotenv()


# Define context using Pydantic
class WeatherContext(BaseModel):
    """Context object for weather operations.

    ToolContext provides access to both the user context AND
    metadata about the tool call itself.
    """

    user_id: str
    location_history: list[str] = []


# Define structured return type
class Weather(BaseModel):
    city: str = Field(description="The city name")
    temperature_range: str = Field(description="The temperature range in Celsius")
    conditions: str = Field(description="The weather conditions")
    forecast: str = Field(description="Brief forecast")


# Tool using ToolContext instead of RunContextWrapper
@function_tool
def get_weather(
    ctx: ToolContext[WeatherContext],
    city: Annotated[str, "The city to get the weather for"],
) -> Weather:
    """Get current weather for a city."""

    # ToolContext provides extra metadata
    print(f"\n[Tool Debug Info]")
    print(f"  Tool name: {ctx.tool_name}")
    print(f"  Call ID: {ctx.tool_call_id}")
    print(f"  Arguments: {ctx.tool_arguments}")
    print(f"  User ID from context: {ctx.context.user_id}\n")

    # Add to location history (modifying context)
    ctx.context.location_history.append(city)

    # Mock weather data
    weather_data = {
        "San Francisco": Weather(
            city="San Francisco",
            temperature_range="14-20°C",
            conditions="Sunny with wind",
            forecast="Clear skies through the weekend",
        ),
        "New York": Weather(
            city="New York",
            temperature_range="18-25°C",
            conditions="Partly cloudy",
            forecast="Possible rain on Tuesday",
        ),
        "London": Weather(
            city="London",
            temperature_range="10-15°C",
            conditions="Overcast with drizzle",
            forecast="Typical London weather continues",
        ),
    }

    return weather_data.get(
        city,
        Weather(
            city=city,
            temperature_range="15-22°C",
            conditions="Variable conditions",
            forecast="Check local weather service",
        ),
    )


@function_tool
def get_location_history(ctx: ToolContext[WeatherContext]) -> str:
    """Get the history of locations queried."""
    print(f"\n[Tool Debug Info]")
    print(f"  Tool name: {ctx.tool_name}")
    print(f"  Call ID: {ctx.tool_call_id}\n")

    if not ctx.context.location_history:
        return "No locations have been queried yet."

    locations = ", ".join(ctx.context.location_history)
    return f"Locations queried: {locations}"


@function_tool
def log_tool_usage(
    ctx: ToolContext[WeatherContext], message: Annotated[str, "Message to log"]
) -> str:
    """Log a message with tool metadata."""
    log_entry = (
        f"[{ctx.tool_call_id}] {ctx.tool_name}: {message} "
        f"(user: {ctx.context.user_id})"
    )
    print(f"\n[Logged]: {log_entry}\n")
    return "Message logged successfully"


async def main():
    print("=== ToolContext with Metadata ===\n")

    # Create context
    weather_context = WeatherContext(user_id="user_12345", location_history=[])

    # Create agent
    agent = Agent[WeatherContext](
        name="Weather Agent",
        instructions="You are a helpful agent that can tell the weather of a given city. You can also track location history.",
        tools=[get_weather, get_location_history, log_tool_usage],
    )

    print("Example 1: Get weather (observe tool metadata)")
    result1 = await Runner.run(
        starting_agent=agent,
        input="What's the weather in San Francisco?",
        context=weather_context,
    )
    print(f"Result: {result1.final_output}\n")

    print("Example 2: Get weather for multiple cities")
    result2 = await Runner.run(
        starting_agent=agent,
        input="Compare the weather in New York and London",
        context=weather_context,
    )
    print(f"Result: {result2.final_output}\n")

    print("Example 3: Check location history")
    result3 = await Runner.run(
        starting_agent=agent,
        input="What locations have I asked about?",
        context=weather_context,
    )
    print(f"Result: {result3.final_output}\n")

    # Verify context was updated
    print(f"Location history in context: {weather_context.location_history}\n")

    print("Example 4: Using log tool")
    result4 = await Runner.run(
        starting_agent=agent,
        input="Log that the user found the weather information helpful",
        context=weather_context,
    )
    print(f"Result: {result4.final_output}\n")

    print("=== ToolContext Benefits ===")
    print("✓ All benefits of RunContextWrapper")
    print("✓ Access to tool name during execution")
    print("✓ Unique tool_call_id for tracking")
    print("✓ Raw tool_arguments for logging/debugging")
    print("✓ Great for audit trails and monitoring")
    print("✓ Useful for debugging and observability")
    print("✓ Works with both dataclasses and Pydantic models")


if __name__ == "__main__":
    asyncio.run(main())
