import asyncio
import os
from dotenv import load_dotenv, find_dotenv
from typing_extensions import TypedDict
from langchain_openai import ChatOpenAI
from langgraph.graph import StateGraph
from visualizer import visualize
from langgraph.graph import START, END
from langchain_mcp_adapters.client import MultiServerMCPClient
from pprint import pformat
from langgraph.prebuilt import create_react_agent

_ = load_dotenv(find_dotenv())  # read local .env file


# Model
llm = ChatOpenAI(model="gpt-4o-mini")


# ============================================================================
# MCP CLIENT SETUP
# ============================================================================


def get_tavily_mcp_url():
    """Get Tavily MCP URL with API key."""
    api_key = os.getenv("TAVILY_API_KEY")
    if not api_key:
        raise ValueError("TAVILY_API_KEY not found in environment")
    return f"https://mcp.tavily.com/mcp/?tavilyApiKey={api_key}"

print(get_tavily_mcp_url())
async def get_mcp_tools():
    """Load tools from Tavily MCP server."""
    client = MultiServerMCPClient(
        {
            "tavily": {
                "url": get_tavily_mcp_url(),
                "transport": "streamable_http",
            }
        }
    )
    tools = await client.get_tools()
    return tools, client


# Global variable to store LLM with search tools
llm_with_search = None
graph = None


# ---------------------------
# Run the graph
# ---------------------------


async def main():
    """Main async function to run the graph."""
    global llm_with_search, graph

    # Initialize MCP tools
    print("Initializing MCP connection to Tavily...")
    mcp_tools, mcp_client = await get_mcp_tools()
    print(f"Loaded {len(mcp_tools)} tools from Tavily MCP\n")

    # Create a ReAct agent that handles tool calling automatically
    graph = create_react_agent(llm, mcp_tools)
    
    # Visualize the graph
    visualize(graph, "graph2.png")

    jobarea = "RPA or AI or UiPath developer/engineer"
    query = f"Search for top jobs in czech republic related to: {jobarea}. List at least 5 relevant job postings with titles and companies. if possible list only jobs available on jobs.cz"
    
    result = await graph.ainvoke({"messages": [("user", query)]})
    
    print("JOBS:")
    # The final result should be in the last AI message
    messages = result.get("messages", [])
    if messages:
        last_message = messages[-1]
        if hasattr(last_message, "content"):
            print(last_message.content)

if __name__ == "__main__":
    asyncio.run(main())
