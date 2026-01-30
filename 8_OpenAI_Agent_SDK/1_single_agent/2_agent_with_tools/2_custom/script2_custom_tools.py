# Custom Tools using @function_tool decorator
# Documentation: https://openai.github.io/openai-agents-python/tools/

from agents import Agent, Runner, function_tool
import yfinance as yf
import asyncio
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()


# Custom Tool 1: Get stock price
@function_tool
def get_stock_price(ticker: str) -> dict:
    """Get the current stock price for a given ticker symbol.

    Args:
        ticker: Stock ticker symbol (e.g., "AAPL", "MSFT", "GOOGL")

    Returns:
        Dictionary with ticker and current price information
    """
    try:
        ticker_info = yf.Ticker(ticker).info
        current_price = ticker_info.get("currentPrice")

        if current_price is None:
            current_price = ticker_info.get("regularMarketPrice")

        return {
            "ticker": ticker,
            "current_price": current_price,
            "currency": ticker_info.get("currency", "USD"),
        }
    except Exception as e:
        return {"ticker": ticker, "error": f"Failed to fetch price: {str(e)}"}


# Custom Tool 2: Get dividend date
@function_tool
def get_dividend_date(ticker: str) -> dict:
    """Get the next dividend payment date for a given ticker symbol.

    Args:
        ticker: Stock ticker symbol (e.g., "AAPL", "MSFT", "JNJ")

    Returns:
        Dictionary with ticker and dividend date information
    """
    try:
        ticker_info = yf.Ticker(ticker).info
        dividend_date = ticker_info.get("dividendDate")

        if dividend_date:
            # Convert timestamp to readable date
            date_str = datetime.fromtimestamp(dividend_date).strftime("%Y-%m-%d")
        else:
            date_str = "No dividend date available"

        return {
            "ticker": ticker,
            "dividend_date": date_str,
            "dividend_rate": ticker_info.get("dividendRate"),
            "dividend_yield": ticker_info.get("dividendYield"),
        }
    except Exception as e:
        return {"ticker": ticker, "error": f"Failed to fetch dividend info: {str(e)}"}


async def main():
    print("=== Example 1: Get Stock Price ===\n")

    price_agent = Agent(
        name="Stock Price Assistant",
        instructions="You help users get current stock prices using the get_stock_price tool.",
        tools=[get_stock_price],
    )

    result1 = await Runner.run(
        price_agent, "What is the current price of Apple stock (AAPL)?"
    )
    print(f"Result: {result1.final_output}\n")

    print("=== Example 2: Get Dividend Date ===\n")

    dividend_agent = Agent(
        name="Dividend Assistant",
        instructions="You help users find dividend payment dates using the get_dividend_date tool.",
        tools=[get_dividend_date],
    )

    result2 = await Runner.run(
        dividend_agent, "When is the next dividend payment for Microsoft (MSFT)?"
    )
    print(f"Result: {result2.final_output}\n")

    print("=== Example 3: Compare Multiple Stocks ===\n")

    compare_agent = Agent(
        name="Stock Comparison Assistant",
        instructions="You compare stock information using available tools.",
        tools=[get_stock_price],
    )

    result3 = await Runner.run(
        compare_agent,
        "Compare the current prices of Apple (AAPL), Microsoft (MSFT), and Google (GOOGL).",
    )
    print(f"Result: {result3.final_output}\n")

    print("=== Example 4: Combined Stock Analysis ===\n")

    analysis_agent = Agent(
        name="Stock Analysis Assistant",
        instructions="You provide comprehensive stock analysis using price and dividend tools.",
        tools=[get_stock_price, get_dividend_date],
    )

    result4 = await Runner.run(
        analysis_agent,
        "Tell me about Johnson & Johnson (JNJ) - what's the current price and when is the next dividend?",
    )
    print(f"Result: {result4.final_output}\n")

    print("=== Custom Tools Benefits ===")
    print("✓ @function_tool decorator for easy definition")
    print("✓ Type hints for parameters and return values")
    print("✓ Docstrings become tool descriptions")
    print("✓ Integration with real data sources (yfinance)")
    print("✓ Error handling for robust operations")
    print("✓ Returns structured data (dictionaries)")


if __name__ == "__main__":
    asyncio.run(main())
