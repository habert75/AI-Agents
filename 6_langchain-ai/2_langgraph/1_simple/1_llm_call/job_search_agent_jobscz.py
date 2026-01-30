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
    visualize(graph, "graph3.png")

    jobarea = "RPA or AI or UiPath developer/engineer"
    query = (
        "Search for top jobs in Czech Republic related to: "
        f"{jobarea}. Only search and return postings that are hosted on jobs.cz "
        "(use site:jobs.cz in all searches). Return 5-10 relevant job postings with "
        "title, company, location, and the direct jobs.cz posting URL (not company or "
        "listing pages). Prefer URLs that include a job ID such as /prace/… or /fp/… "
        "with numeric IDs. If fewer than 5 exist on jobs.cz, return only the ones from "
        "jobs.cz and state that fewer were found."
    )
    
    result = await graph.ainvoke(
        {
            "messages": [
                (
                    "system",
                    "You are a strict job-search agent. You must only use and return job "
                    "postings from the domain jobs.cz. Ignore or discard any result that is "
                    "not on jobs.cz. Always include the direct jobs.cz job posting URL (not "
                    "company, category, or search pages). Prefer URLs containing /prace/ or "
                    "/fp/ with a job ID. If a URL is not a direct posting, omit it.",
                ),
                ("user", query),
            ]
        }
    )
    
    print("JOBS:")
    # The final result should be in the last AI message
    messages = result.get("messages", [])
    if messages:
        last_message = messages[-1]
        if hasattr(last_message, "content"):
            print(last_message.content)

if __name__ == "__main__":
    asyncio.run(main())
