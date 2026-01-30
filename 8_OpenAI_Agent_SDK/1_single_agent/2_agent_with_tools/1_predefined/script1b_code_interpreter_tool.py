# Predefined Tool: CodeInterpreterTool
# Documentation: https://openai.github.io/openai-agents-python/tools/

from agents import Agent, Runner, CodeInterpreterTool
import asyncio
from dotenv import load_dotenv

load_dotenv()


async def main():
    print("=== Code Interpreter Tool Demo ===\n")

    # Create an agent with code execution capability
    code_agent = Agent(
        name="Code Assistant",
        instructions="You help users with code execution, calculations, and data analysis. Use the code interpreter to run Python code safely.",
        tools=[
            CodeInterpreterTool(
                tool_config={"type": "code_interpreter", "container": {"type": "auto"}},
            )
        ],
    )

    print("Example 1: Mathematical calculations")
    result1 = await Runner.run(
        code_agent,
        "Calculate the fibonacci sequence for the first 10 numbers and show the result.",
    )
    print(f"Result: {result1.final_output}\n")

    print("Example 2: Data analysis")
    result2 = await Runner.run(
        code_agent, "Generate a list of prime numbers between 1 and 100."
    )
    print(f"Result: {result2.final_output}\n")

    print("Example 3: Statistical calculations")
    result3 = await Runner.run(
        code_agent,
        "Calculate the mean, median, and standard deviation of this dataset: [23, 45, 67, 12, 89, 34, 56, 78, 90, 43]",
    )
    print(f"Result: {result3.final_output}\n")

    print("Example 4: Complex algorithm")
    result4 = await Runner.run(
        code_agent,
        "Implement the bubble sort algorithm to sort [64, 34, 25, 12, 22, 11, 90] and show the sorted result.",
    )
    print(f"Result: {result4.final_output}\n")

    print("=== CodeInterpreterTool Benefits ===")
    print("✓ Safe Python code execution in sandbox")
    print("✓ Perfect for calculations and data analysis")
    print("✓ Can generate visualizations and charts")
    print("✓ Execute complex algorithms")
    print("✓ Process and analyze data programmatically")
    print("✓ Great for mathematical and scientific tasks")


if __name__ == "__main__":
    asyncio.run(main())
