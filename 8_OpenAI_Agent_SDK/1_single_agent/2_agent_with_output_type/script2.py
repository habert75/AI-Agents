# Example 2: Person Information Extraction with Structured Output
# Documentation: https://openai.github.io/openai-agents-python/

from agents import Agent, Runner
from pydantic import BaseModel
import asyncio
from dotenv import load_dotenv

load_dotenv()


class PersonInfo(BaseModel):
    """Structured output for person information."""

    name: str
    age: int
    occupation: str
    country: str


async def main():
    print("=== Person Information Extraction ===\n")

    person_agent = Agent(
        name="Info Extractor",
        instructions="You extract structured information about people from text.",
        output_type=PersonInfo,
    )

    result = await Runner.run(person_agent, "Tell me about Albert Einstein")

    # Access the structured output
    person = result.final_output_as(PersonInfo)
    print(f"Name: {person.name}")
    print(f"Age: {person.age}")
    print(f"Occupation: {person.occupation}")
    print(f"Country: {person.country}\n")

    print("=== Benefits of Structured Outputs ===")
    print("✓ Better integration with downstream systems")
    print("✓ No need for manual JSON parsing")
    print("✓ Automatic validation")


if __name__ == "__main__":
    asyncio.run(main())
