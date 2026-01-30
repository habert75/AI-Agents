# Example 1: Movie Review with Structured Output
# Documentation: https://openai.github.io/openai-agents-python/

from agents import Agent, Runner
from pydantic import BaseModel
import asyncio
from dotenv import load_dotenv

load_dotenv()


class MovieReview(BaseModel):
    """Structured output for a movie review."""

    title: str
    rating: int  # 1-10
    genre: str
    summary: str
    recommendation: bool


async def main():
    print("=== Movie Review with Structured Output ===\n")

    # Create an agent that returns structured output
    movie_agent = Agent(
        name="Movie Reviewer",
        instructions="You analyze movies and provide structured reviews.",
        output_type=MovieReview,
    )

    result = await Runner.run(movie_agent, "Review the movie 'Inception'")
    print("=== Result ===")
    print(result)

    # Access the structured output
    review = result.final_output_as(MovieReview)

    print("=== Movie Review ===")
    print(review)
    print(" --------------------------- ")
    print(f"Title: {review.title}")
    print(f"Rating: {review.rating}/10")
    print(f"Genre: {review.genre}")
    print(f"Summary: {review.summary}")
    print(f"Recommended: {review.recommendation}\n")

    print("=== Benefits of Structured Outputs ===")
    print("✓ Type-safe responses")
    print("✓ Easy to parse and validate")
    print("✓ Guaranteed schema compliance")


if __name__ == "__main__":
    asyncio.run(main())
