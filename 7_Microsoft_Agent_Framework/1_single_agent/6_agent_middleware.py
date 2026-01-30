import asyncio
from typing import Awaitable, Callable
from agent_framework import (
    ChatAgent,
    ai_function,
    AgentRunContext,
    FunctionInvocationContext,
)
from agent_framework.openai import OpenAIChatClient
import yfinance as yf
from dotenv import load_dotenv

load_dotenv()


# Tools
@ai_function(
    name="get_stock_price",
    description="Get the current stock price for a given ticker symbol.",
)
def get_stock_price(ticker: str) -> dict:
    """Retrieve the current stock price for a given ticker symbol.

    Args:
        ticker: The stock ticker symbol (e.g., 'AAPL', 'GOOGL').

    Returns:
        A dictionary containing:
            - 'ticker': The provided ticker symbol.
            - 'current_price': The current stock price, or None if unavailable.
    """
    ticker_info = yf.Ticker(ticker).info
    current_price = ticker_info.get("currentPrice")
    return {"ticker": ticker, "current_price": current_price}


@ai_function(
    name="get_dividend_date",
    description="Get the next dividend date for a given ticker symbol.",
)
def get_dividend_date(ticker: str) -> dict:
    """Retrieve the next dividend date for a given ticker symbol.

    Args:
        ticker: The stock ticker symbol (e.g., 'AAPL', 'GOOGL').

    Returns:
        A dictionary containing:
            - 'ticker': The provided ticker symbol.
            - 'dividend_date': The date of the next dividend payment (as a UNIX timestamp), or None if unavailable.
    """
    ticker_info = yf.Ticker(ticker).info
    dividend_date = ticker_info.get("dividendDate")
    return {"ticker": ticker, "dividend_date": dividend_date}


# Agent Middleware
async def logging_agent_middleware(
    context: AgentRunContext,
    next: Callable[[AgentRunContext], Awaitable[None]],
) -> None:
    """Simple middleware that logs agent execution."""
    print("Agent starting...")

    print(context)

    # Continue to agent execution
    await next(context)

    print("Agent finished!")


# Function middleware
async def logging_function_middleware(
    context: FunctionInvocationContext,
    next: Callable[[FunctionInvocationContext], Awaitable[None]],
) -> None:
    """Middleware that logs function calls."""
    print(f"Calling function: {context.function.name}")

    await next(context)

    print(f"Function result: {context.result}")


async def main():

    # model
    model = OpenAIChatClient(model_id="gpt-5-mini")

    # agent
    agent = ChatAgent(
        chat_client=model,
        instructions="You are an AI agent.",
        tools=[get_stock_price, get_dividend_date],
        middleware=[logging_agent_middleware, logging_function_middleware],
    )

    query = "What is a price of MSFT?"
    print(f"User: {query}")

    async with agent:
        # Sync
        result = await agent.run(query)
        print(f"Result: {result}\n")


if __name__ == "__main__":
    import asyncio

    asyncio.run(main())
