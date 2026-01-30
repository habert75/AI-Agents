"""
Agent with MCP (Model Context Protocol) - Streamable HTTP Transport

This example demonstrates connecting an agent to an MCP server via Streamable HTTP.
The MCP server provides financial tools (stock prices, dividend dates) and resources.

MCP Server Location: /home/lukas/Projects/Github/lukaskellerstein/ai/15_MCP/3_STREAMABLE_HTTP/1_simplest_http/my_server
MCP Server URL: http://localhost:8002/mcp

Documentation: https://openai.github.io/openai-agents-python/mcp/

Prerequisites:
- MCP server must be running at http://localhost:8002/mcp
- Start the server with: cd /home/lukas/Projects/Github/lukaskellerstein/ai/15_MCP/3_STREAMABLE_HTTP/1_simplest_http/my_server && uv run server.py
"""

import asyncio
from agents import Agent, Runner, gen_trace_id, trace
from agents.mcp import MCPServerStreamableHttp
from agents.model_settings import ModelSettings
from dotenv import load_dotenv

load_dotenv()


async def run_agent_with_mcp(mcp_server):
    """Run the agent with MCP server tools."""

    # Create an agent that uses the MCP server's tools
    agent = Agent(
        name="Finance Assistant",
        instructions="You are a helpful financial assistant. Use the available tools to answer questions about stocks, including prices and dividend information.",
        mcp_servers=[mcp_server],
        # Require tool usage for demonstration
        model_settings=ModelSettings(tool_choice="auto"),
    )

    print("=" * 60)
    print("Example 1: Get Stock Price")
    print("=" * 60)
    message = "What is the current price of Apple stock (AAPL)?"
    print(f"User: {message}\n")
    result = await Runner.run(starting_agent=agent, input=message)
    print(f"Assistant: {result.final_output}\n")

    print("=" * 60)
    print("Example 2: Get Dividend Date")
    print("=" * 60)
    message = "When is the next dividend payment date for Microsoft (MSFT)?"
    print(f"User: {message}\n")
    result = await Runner.run(starting_agent=agent, input=message)
    print(f"Assistant: {result.final_output}\n")

    print("=" * 60)
    print("Example 3: Multiple Stock Analysis")
    print("=" * 60)
    message = "Compare the current prices of Apple (AAPL) and Google (GOOGL)."
    print(f"User: {message}\n")
    result = await Runner.run(starting_agent=agent, input=message)
    print(f"Assistant: {result.final_output}\n")

    print("=" * 60)
    print("Example 4: Combined Information")
    print("=" * 60)
    message = "Get the current price and next dividend date for Tesla (TSLA)."
    print(f"User: {message}\n")
    result = await Runner.run(starting_agent=agent, input=message)
    print(f"Assistant: {result.final_output}\n")


async def main():
    """Main entry point - connects to MCP server and runs examples."""

    print("=" * 60)
    print("MCP Streamable HTTP Example")
    print("=" * 60)
    print("Connecting to MCP server at: http://0.0.0.0:8055/mcp")
    print("Server provides tools: get_stock_price, get_dividend_date")
    print("=" * 60)
    print()

    try:
        # Connect to the MCP server via Streamable HTTP
        async with MCPServerStreamableHttp(
            name="Finance MCP Server",
            params={
                "url": "http://0.0.0.0:8055/mcp",
            },
        ) as server:
            # Generate a trace ID for observability
            trace_id = gen_trace_id()

            # Run with tracing enabled
            with trace(
                workflow_name="MCP Streamable HTTP Finance Example", trace_id=trace_id
            ):
                print(
                    f"📊 View trace: https://platform.openai.com/traces/trace?trace_id={trace_id}\n"
                )

                # Run the agent examples
                await run_agent_with_mcp(server)

        print("\n" + "=" * 60)
        print("✓ All examples completed successfully!")
        print("=" * 60)

    except Exception as e:
        print(f"\n❌ Error connecting to MCP server: {e}")
        print("\nTroubleshooting:")
        print("1. Make sure the MCP server is running:")
        print(
            "   cd /home/lukas/Projects/Github/lukaskellerstein/ai/15_MCP/3_STREAMABLE_HTTP/1_simplest_http/my_server"
        )
        print("   uv run server.py")
        print("\n2. Verify the server is accessible:")
        print("   curl http://0.0.0.0:8055/mcp")
        print("\n3. Check for port conflicts (server should be on port 8002)")


if __name__ == "__main__":
    asyncio.run(main())
