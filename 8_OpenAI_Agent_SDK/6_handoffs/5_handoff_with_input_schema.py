"""
Handoff with Input Schema and Validation

Demonstrates how to use input schemas to validate and structure data passed
during handoffs. This ensures the receiving agent gets properly formatted input.

Pattern:
    Agent 1 -> [Validate with JSON Schema] -> Agent 2

Use Case:
    When you need structured data for handoffs (e.g., booking systems, forms,
    structured workflows) and want to ensure data quality and completeness.

Documentation: https://openai.github.io/openai-agents-python/ref/handoffs/
"""

import asyncio
from typing import Any, Dict
from agents import Agent, Runner, function_tool, handoff, trace
from dotenv import load_dotenv

load_dotenv()


# Tools for the booking agent
@function_tool
def check_room_availability(hotel_id: str, check_in: str, check_out: str, guests: int) -> str:
    """Check room availability at a hotel.

    Args:
        hotel_id: Hotel ID
        check_in: Check-in date (YYYY-MM-DD)
        check_out: Check-out date (YYYY-MM-DD)
        guests: Number of guests

    Returns:
        Availability status
    """
    return f"Hotel {hotel_id}: Deluxe Room available from {check_in} to {check_out} for {guests} guests. Rate: $200/night."


@function_tool
def create_reservation(
    hotel_id: str,
    check_in: str,
    check_out: str,
    guests: int,
    customer_name: str,
    customer_email: str
) -> str:
    """Create a hotel reservation.

    Args:
        hotel_id: Hotel ID
        check_in: Check-in date
        check_out: Check-out date
        guests: Number of guests
        customer_name: Customer name
        customer_email: Customer email

    Returns:
        Reservation confirmation
    """
    return f"Reservation confirmed! Booking ID: RES-{hotel_id}-12345 for {customer_name} ({customer_email}). {guests} guests from {check_in} to {check_out}."


@function_tool
def send_confirmation_email(email: str, booking_id: str) -> str:
    """Send reservation confirmation email.

    Args:
        email: Customer email
        booking_id: Booking ID

    Returns:
        Email sent confirmation
    """
    return f"Confirmation email sent to {email} with booking details for {booking_id}."


async def main():
    print("=== Handoff with Input Schema and Validation ===\n")

    # Define JSON schemas for structured handoff inputs
    hotel_booking_schema = {
        "type": "object",
        "properties": {
            "hotel_id": {
                "type": "string",
                "description": "The hotel ID (e.g., HTL-001)"
            },
            "check_in": {
                "type": "string",
                "description": "Check-in date in YYYY-MM-DD format"
            },
            "check_out": {
                "type": "string",
                "description": "Check-out date in YYYY-MM-DD format"
            },
            "guests": {
                "type": "integer",
                "description": "Number of guests",
                "minimum": 1,
                "maximum": 6
            },
            "customer_name": {
                "type": "string",
                "description": "Customer's full name"
            },
            "customer_email": {
                "type": "string",
                "description": "Customer's email address",
                "format": "email"
            }
        },
        "required": ["hotel_id", "check_in", "check_out", "guests", "customer_name", "customer_email"],
        "additionalProperties": False
    }

    confirmation_schema = {
        "type": "object",
        "properties": {
            "booking_id": {
                "type": "string",
                "description": "The booking confirmation ID"
            },
            "customer_email": {
                "type": "string",
                "description": "Customer's email address",
                "format": "email"
            }
        },
        "required": ["booking_id", "customer_email"],
        "additionalProperties": False
    }

    # Level 3: Confirmation agent (sends emails)
    confirmation_agent = Agent(
        name="Confirmation Agent",
        instructions=(
            "You send booking confirmation emails. You will receive a booking_id and "
            "customer_email in a structured format. Use the send_confirmation_email tool."
        ),
        tools=[send_confirmation_email],
    )

    # Level 2: Booking agent (creates reservations)
    booking_agent = Agent(
        name="Booking Agent",
        instructions=(
            "You handle hotel reservations. You will receive structured booking information "
            "including hotel_id, dates, guests, and customer details. Use the create_reservation "
            "tool to book, then handoff to Confirmation Agent to send the email."
        ),
        tools=[create_reservation],
        handoffs=[
            handoff(
                confirmation_agent,
                tool_name="send_confirmation",
                tool_description="Send booking confirmation email after successful reservation",
                input_json_schema=confirmation_schema
            )
        ],
    )

    # Level 1: Inquiry agent (checks availability)
    inquiry_agent = Agent(
        name="Inquiry Agent",
        instructions=(
            "You help customers check hotel availability. After confirming availability, "
            "if the customer wants to book, handoff to the Booking Agent with all required "
            "information in the proper format: hotel_id, check_in, check_out, guests, "
            "customer_name, and customer_email. Make sure all fields are collected before handoff."
        ),
        tools=[check_room_availability],
        handoffs=[
            handoff(
                booking_agent,
                tool_name="create_booking",
                tool_description="Create a hotel reservation with customer and booking details",
                input_json_schema=hotel_booking_schema
            )
        ],
    )

    # Test scenarios
    print("=" * 70)
    print("Scenario 1: Complete Booking Flow with Structured Data")
    print("=" * 70)
    print("Customer provides all information correctly\n")

    with trace("Complete Booking"):
        # Step 1: Check availability
        result = await Runner.run(
            inquiry_agent,
            input=(
                "Hi! I'd like to check if hotel HTL-001 has availability "
                "from 2024-04-01 to 2024-04-05 for 2 guests."
            )
        )
        print("Step 1 - Availability Check:")
        print(result.final_output)
        print()

        # Step 2: Proceed with booking
        result = await Runner.run(
            inquiry_agent,
            input=result.to_input_list() + [{
                "content": (
                    "Great! Yes, I'd like to book that. My name is John Smith and "
                    "my email is john.smith@example.com."
                ),
                "role": "user"
            }]
        )
        print("\nStep 2 - Booking Creation:")
        print(result.final_output)

    print("\n\n" + "=" * 70)
    print("Scenario 2: Missing Information - Agent Must Collect")
    print("=" * 70)
    print("Customer provides incomplete information\n")

    with trace("Incomplete Information"):
        result = await Runner.run(
            inquiry_agent,
            input=(
                "I want to book a hotel for next week. Can you help?"
            )
        )
        print("Agent Response (should request missing information):")
        print(result.final_output)

    print("\n\n" + "=" * 70)
    print("Handoff with Input Schema Pattern Completed!")
    print("\nKey Concepts:")
    print("✓ Input JSON Schema: Define structure for handoff data")
    print("✓ Data Validation: Ensure required fields are provided")
    print("✓ Type Safety: Validate data types (string, integer, email, etc.)")
    print("✓ Clear Contracts: Explicit requirements between agents")

    print("\nSchema Definition:")
    print("- type: Data type (object, string, integer, etc.)")
    print("- properties: Define each field with type and description")
    print("- required: List of mandatory fields")
    print("- format: Special formats (email, date, url, etc.)")
    print("- minimum/maximum: Constraints for numbers")
    print("- additionalProperties: Allow/disallow extra fields")

    print("\nBenefits of Input Schemas:")
    print("1. Data Validation: Catch missing/invalid data before handoff")
    print("2. Documentation: Schema serves as API contract between agents")
    print("3. Type Safety: Ensure correct data types are passed")
    print("4. Better UX: Agent prompts user for missing information")
    print("5. Maintainability: Clear expectations for each handoff")

    print("\nCommon Use Cases:")
    print("- Booking systems (hotels, flights, restaurants)")
    print("- Form submissions (applications, registrations)")
    print("- E-commerce (checkout, orders)")
    print("- Structured workflows (approvals, multi-step processes)")
    print("- API integrations (ensuring correct data format)")

    print("\nHow to use input schemas:")
    print("1. Define JSON schema with required fields and types")
    print("2. Pass schema to handoff() using input_json_schema parameter")
    print("3. Sending agent must gather all required fields")
    print("4. Receiving agent gets validated, structured data")


if __name__ == "__main__":
    asyncio.run(main())
