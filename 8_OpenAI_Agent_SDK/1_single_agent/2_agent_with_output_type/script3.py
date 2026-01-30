# Example 3: Math Problem Solver with Step-by-Step Reasoning
# Documentation: https://openai.github.io/openai-agents-python/

from agents import Agent, Runner
from pydantic import BaseModel
import asyncio
from dotenv import load_dotenv

load_dotenv()


class MathProblem(BaseModel):
    """Structured output for a math problem solution."""

    problem: str
    solution: int
    steps: list[str]
    difficulty: str


async def main():
    print("=== Math Problem with Steps ===\n")

    math_agent = Agent(
        name="Math Solver",
        instructions="You solve math problems and show your work step by step.",
        output_type=MathProblem,
    )

    result = await Runner.run(math_agent, "Solve: What is 15 multiplied by 8?")

    # Access the structured output
    solution = result.final_output_as(MathProblem)
    print(f"Problem: {solution.problem}")
    print(f"Solution: {solution.solution}")
    print(f"Difficulty: {solution.difficulty}")
    print("\nSteps:")
    for i, step in enumerate(solution.steps, 1):
        print(f"  {i}. {step}")

    print("\n=== Benefits of Structured Outputs ===")
    print("✓ Complex nested data structures")
    print("✓ Lists and arrays support")
    print("✓ Consistent output format")


if __name__ == "__main__":
    asyncio.run(main())
