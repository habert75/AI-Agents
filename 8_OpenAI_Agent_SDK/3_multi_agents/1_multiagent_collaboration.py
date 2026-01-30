"""
Multi-Agent Pattern: Collaboration (Agents as Tools)

Demonstrates collaboration where specialized agents are used as tools
by an orchestrator agent that coordinates their work.

Pattern:
    Orchestrator Agent
         ├─> calls Tool Agent 1 (as tool)
         ├─> calls Tool Agent 2 (as tool)
         └─> calls Tool Agent 3 (as tool)

Use Case:
    Travel planning: Orchestrator coordinates flight, hotel, and activity booking agents
"""

import asyncio
from agents import Agent, Runner, trace, function_tool
from dotenv import load_dotenv

load_dotenv()


# Regular function tool for reference
@function_tool
async def get_current_date() -> str:
    """Get the current date for travel planning."""
    return "2024-03-15"


async def main():
    print("=== Collaboration Pattern: Agents as Tools ===\n")

    # Specialized agents that will be used as tools
    flight_agent = Agent(
        name="Flight Specialist",
        instructions=(
            "You are a flight booking specialist. When given travel details "
            "(origin, destination, dates), provide flight recommendations. "
            "Be specific with airlines and prices."
        ),
    )

    hotel_agent = Agent(
        name="Hotel Specialist",
        instructions=(
            "You are a hotel booking specialist. When given a destination and dates, "
            "recommend hotels with ratings and price ranges."
        ),
    )

    activity_agent = Agent(
        name="Activity Specialist",
        instructions=(
            "You are a local activities specialist. When given a destination, "
            "recommend popular activities and attractions."
        ),
    )

    # Orchestrator agent that uses other agents as tools
    travel_orchestrator = Agent(
        name="Travel Orchestrator",
        instructions=(
            "You are a travel planning coordinator. Help users plan their trips by "
            "coordinating flight bookings, hotel reservations, and activity recommendations. "
            "Use your specialized tools to gather information, then create a comprehensive "
            "travel itinerary. Always use get_current_date first to know today's date."
        ),
        tools=[
            get_current_date,
            flight_agent.as_tool(
                tool_name="search_flights",
                tool_description="Search for flights between origin and destination cities with dates",
            ),
            hotel_agent.as_tool(
                tool_name="search_hotels",
                tool_description="Search for hotels in a destination city with check-in/out dates",
            ),
            activity_agent.as_tool(
                tool_name="get_activities",
                tool_description="Get recommended activities and attractions for a destination",
            ),
        ],
    )

    # User request
    user_request = (
        "I want to plan a 3-day trip to Paris from London, leaving on March 20, 2024. "
        "I need flights, a hotel, and suggestions for things to do."
    )

    with trace("Collaboration Pattern - Travel Planning"):
        print("User Request:")
        print(f"{user_request}\n")
        print("-" * 70)

        # The orchestrator will intelligently call the specialized agents as tools
        result = await Runner.run(starting_agent=travel_orchestrator, input=user_request)

        print("\n" + "=" * 70)
        print("Travel Itinerary:")
        print("=" * 70)
        print(result.final_output)

    print("\n" + "=" * 70)
    print("Collaboration pattern completed!")
    print("\nKey Benefits:")
    print("✓ Modular: Each specialist focuses on one domain")
    print("✓ Reusable: Agents can be used in different orchestrations")
    print("✓ Intelligent: Orchestrator decides when to call which specialist")
    print("✓ Scalable: Easy to add new specialist agents as tools")

    print("\nHow it works:")
    print("1. Orchestrator receives the user request")
    print("2. Orchestrator decides which specialist agents to call (as tools)")
    print("3. Each specialist returns results to the orchestrator")
    print("4. Orchestrator synthesizes all results into final output")


if __name__ == "__main__":
    asyncio.run(main())
