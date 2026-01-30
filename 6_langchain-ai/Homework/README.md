# LangGraph Individual Agent

This directory contains `langgraph_individual_agent.py`, an agent that:
- Retrieves documents about an individual from a ChromaDB vector store.
- Queries Tavily MCP tools (best-effort) for additional information.
- Combines results and saves them to `<Name>_combined.txt` in the current working directory.

Prerequisites
- Python 3.10+ recommended
- A Python environment with these packages installed (example):
  pip install chromadb python-dotenv langchain-openai langchain_mcp_adapters langchain_core langchain

Environment
- Create a `.env` file (or set env vars) with at least:
  - `TAVILY_API_KEY` — required to connect to the Tavily MCP server.
  - Optional: `CHROMA_PATH` — path to persistent Chroma DB (defaults to `./chroma_db`).
  - Optional: `OPENAI_MODEL` — model name used by the agent (defaults to `gpt-5-mini`).

Running the agent (CLI)
1. From the `Homework` directory run:

```bash
python langgraph_individual_agent.py
```

2. Follow prompts:
- Enter the individual's name
- Enter the question/query about the individual

The script will attempt to contact Tavily MCP (if `TAVILY_API_KEY` is present) and Chroma DB, then save combined output to a file named like `Firstname_Lastname_combined.txt` in the current working directory.

Notes about UV / HTTP
- The current implementation runs as a CLI agent (interactive loop), matching the `2_react/main.py` agent pattern.
- If you want an HTTP endpoint (FastAPI + `uvicorn`) to call the agent programmatically, I can add a small ASGI wrapper and `uvicorn` entrypoint — tell me if you want that.

Troubleshooting
- If the script fails to find your Chroma collections, ensure `CHROMA_PATH` points to a Chroma persistent directory or populate a collection using your existing tooling.
- If MCP connection fails, verify `TAVILY_API_KEY` and network connectivity to Tavily MCP.

Files
- `langgraph_individual_agent.py` — main agent script (interactive CLI)
- `<Name>_combined.txt` — generated output files after running the tool

Want me to add a `requirements.txt` and an optional FastAPI/uvicorn wrapper? Reply and I will add them.
