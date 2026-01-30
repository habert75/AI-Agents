import asyncio
from agent_framework import ChatAgent, ai_function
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


async def main():

    # model
    model = OpenAIChatClient(model_id="gpt-5-mini")

    # agent
    agent = ChatAgent(
        chat_client=model,
        instructions="You are an AI agent.",
        tools=[get_stock_price, get_dividend_date],
    )

    query = "What is a price of MSFT?"
    print(f"User: {query}")

    # Sync
    result = await agent.run(query)
    print(f"Result: {result}\n")

    # Async with streaming
    async for chunk in agent.get_streaming_response(
        query,
        tools=[get_stock_price, get_dividend_date],
        tool_choice="auto",
    ):
        print("Received chunk:")
        print(chunk)
        # if chunk.text:
        #     print(chunk.text, end="")


if __name__ == "__main__":
    import asyncio

    asyncio.run(main())
