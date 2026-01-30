# Agent with MCP (Model Context Protocol)

This project demonstrates connecting an OpenAI agent to an MCP server using **Streamable HTTP** transport. The agent can use tools provided by the MCP server to get real-time stock market data.

Documentation: https://openai.github.io/openai-agents-python/mcp/

---

## What is MCP?

**Model Context Protocol (MCP)** is an open protocol that standardizes how applications provide context to LLMs. It enables agents to:
- Access external tools and APIs
- Query databases and services
- Read files and resources
- Use prompts defined by servers

**Key Benefits:**
- **Standardized**: One protocol for all integrations
- **Scalable**: Connect to multiple servers
- **Reusable**: Same server works with any MCP client
- **Extensible**: Add new capabilities without changing agent code

---

## MCP Server Used

This example connects to a custom MCP server located at:
```
/home/lukas/Projects/Github/lukaskellerstein/ai/15_MCP/3_STREAMABLE_HTTP/1_simplest_http/my_server
```

**Server Details:**
- **Transport**: Streamable HTTP
- **URL**: `http://localhost:8002/mcp`
- **Server Name**: `mcp-finance`

**Tools Provided:**
1. **get_stock_price(ticker)** - Get current stock price
2. **get_dividend_date(ticker)** - Get next dividend payment date

**Additional Features:**
- Resources (text files, images)
- Prompts (stock-summary, investment-evaluation)

---

## Architecture

```
┌─────────────────┐
│  OpenAI Agent   │
│  (This script)  │
└────────┬────────┘
         │ MCPServerStreamableHttp
         │
         ▼
┌─────────────────┐
│   HTTP Server   │
│  localhost:8002 │
│     /mcp        │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│   MCP Server    │
│  mcp-finance    │
│                 │
│  - Tools        │
│  - Resources    │
│  - Prompts      │
└─────────────────┘
         │
         ▼
┌─────────────────┐
│  Yahoo Finance  │
│  (yfinance)     │
└─────────────────┘
```

---

## Prerequisites

### 1. MCP Server Must Be Running

The MCP server must be started **before** running this script.

**Start the server:**
```bash
cd /home/lukas/Projects/Github/lukaskellerstein/ai/15_MCP/3_STREAMABLE_HTTP/1_simplest_http/my_server
uv run server.py
```

**Verify server is running:**
```bash
# Check if server is responding
curl http://localhost:8002/mcp

# You should see server info or get a valid response
```

### 2. Dependencies Installed

```bash
# Activate virtual environment
source .venv/bin/activate

# Dependencies should already be installed
uv sync
```

---

## Running the Example

```bash
# 1. Start MCP server (in separate terminal)
cd /home/lukas/Projects/Github/lukaskellerstein/ai/15_MCP/3_STREAMABLE_HTTP/1_simplest_http/my_server
uv run server.py

# 2. Run this script (in this directory)
python script.py
```

---

## Examples Demonstrated

### Example 1: Get Stock Price
```
User: What is the current price of Apple stock (AAPL)?
Assistant: [Uses get_stock_price tool to fetch AAPL price]
```

### Example 2: Get Dividend Date
```
User: When is the next dividend payment date for Microsoft (MSFT)?
Assistant: [Uses get_dividend_date tool to fetch MSFT dividend info]
```

### Example 3: Multiple Stock Analysis
```
User: Compare the current prices of Apple (AAPL) and Google (GOOGL).
Assistant: [Uses get_stock_price multiple times to compare prices]
```

### Example 4: Combined Information
```
User: Get the current price and next dividend date for Tesla (TSLA).
Assistant: [Uses both get_stock_price and get_dividend_date tools]
```

---

## Code Walkthrough

### 1. Connect to MCP Server

```python
from agents.mcp import MCPServerStreamableHttp

async with MCPServerStreamableHttp(
    name="Finance MCP Server",
    params={
        "url": "http://localhost:8002/mcp",
    },
) as server:
    # Server connection is established
    # Tools are automatically discovered
```

### 2. Create Agent with MCP Server

```python
from agents import Agent

agent = Agent(
    name="Finance Assistant",
    instructions="You are a helpful financial assistant...",
    mcp_servers=[server],  # Connect to MCP server
)
```

The agent automatically:
- Discovers available tools from the server
- Registers them as callable functions
- Uses them when appropriate

### 3. Run Agent Queries

```python
from agents import Runner

result = await Runner.run(
    starting_agent=agent,
    input="What is the current price of Apple stock (AAPL)?"
)
print(result.final_output)
```

The agent:
1. Understands the user's question
2. Decides to use `get_stock_price` tool
3. Calls the MCP server with parameters
4. Receives the result
5. Formulates a natural language response

### 4. Tracing Support

```python
from agents import gen_trace_id, trace

trace_id = gen_trace_id()
with trace(workflow_name="MCP Example", trace_id=trace_id):
    print(f"View trace: https://platform.openai.com/traces/trace?trace_id={trace_id}")
    # Run agent...
```

View detailed execution traces on OpenAI platform.

---

## MCP Server Structure

The MCP server at `/home/lukas/...` provides:

### Tools
```python
# 1. get_stock_price
{
    "name": "get_stock_price",
    "description": "Get the current stock price.",
    "inputSchema": {
        "type": "object",
        "properties": {
            "ticker": {"type": "string"}
        },
        "required": ["ticker"]
    }
}

# 2. get_dividend_date
{
    "name": "get_dividend_date",
    "description": "Get the next dividend date of a stock.",
    "inputSchema": {
        "type": "object",
        "properties": {
            "ticker": {"type": "string"}
        },
        "required": ["ticker"]
    }
}
```

### Resources
- `string:///hello` - Simple text resource
- `string:///sample.txt` - Sample text file
- `binary:///image` - Image in binary format

### Prompts
- `stock-summary` - Generate stock performance summary
- `investment-evaluation` - Evaluate investment opportunity

---

## Streamable HTTP Transport

**What is Streamable HTTP?**

Streamable HTTP is an MCP transport protocol that:
- Uses standard HTTP requests
- Supports streaming responses
- Works with any HTTP server
- No special client requirements

**Why use Streamable HTTP?**
- ✓ Simple to deploy (standard web server)
- ✓ Works through firewalls
- ✓ Easy to secure (HTTPS, auth headers)
- ✓ Scalable (load balancers, CDN)
- ✓ Familiar to developers

**Alternatives:**
- **stdio** - Run server as subprocess (local only)
- **SSE** - Server-Sent Events (one-way streaming)
- **WebSocket** - Full-duplex communication

---

## Troubleshooting

### Error: Connection Refused

**Problem:** Cannot connect to MCP server

**Solution:**
```bash
# 1. Check if server is running
curl http://localhost:8002/mcp

# 2. Start the server
cd /home/lukas/Projects/Github/lukaskellerstein/ai/15_MCP/3_STREAMABLE_HTTP/1_simplest_http/my_server
uv run server.py

# 3. Check port is correct (should be 8002)
netstat -an | grep 8002
```

### Error: No Tools Found

**Problem:** Agent cannot discover tools from MCP server

**Solution:**
- Verify server is properly exposing tools
- Check server logs for errors
- Ensure `@server.list_tools()` is implemented

### Error: Tool Execution Failed

**Problem:** Tool call returns error

**Solution:**
- Check MCP server logs for errors
- Verify tool implementation is working
- Test tool directly via curl or MCP inspector

### Port Already in Use

**Problem:** Port 8002 is already occupied

**Solution:**
```bash
# Find process using port 8002
lsof -i :8002

# Kill the process or change server port in server.py
```

---

## MCP vs Other Integration Methods

| Feature | MCP | Custom API | Function Tools |
|---------|-----|-----------|----------------|
| **Standardized** | ✅ | ❌ | ❌ |
| **Reusable** | ✅ | ❌ | ⚠️ |
| **Discovery** | ✅ Auto | ❌ Manual | ⚠️ Manual |
| **Multiple Servers** | ✅ Easy | ⚠️ Complex | ❌ N/A |
| **Remote Access** | ✅ Yes | ✅ Yes | ❌ Local only |
| **Setup Complexity** | ⚠️ Moderate | ⚠️ High | ✅ Low |

**When to use MCP:**
- Multiple agents need same tools
- Tools provided by external service
- Need standardized integration
- Want tool discovery
- Remote server access

**When to use Function Tools:**
- Simple, local functions
- One-off integrations
- Rapid prototyping
- No external server needed

---

## Advanced Usage

### Multiple MCP Servers

```python
finance_server = MCPServerStreamableHttp(
    name="Finance Server",
    params={"url": "http://localhost:8002/mcp"}
)

weather_server = MCPServerStreamableHttp(
    name="Weather Server",
    params={"url": "http://localhost:8003/mcp"}
)

agent = Agent(
    name="Multi-Server Agent",
    mcp_servers=[finance_server, weather_server],
)
```

### Custom Headers (Authentication)

```python
server = MCPServerStreamableHttp(
    name="Protected Server",
    params={
        "url": "http://api.example.com/mcp",
        "headers": {
            "Authorization": "Bearer YOUR_TOKEN",
            "X-API-Key": "your-api-key",
        }
    }
)
```

### Error Handling

```python
try:
    async with MCPServerStreamableHttp(...) as server:
        # Use server
        result = await Runner.run(agent, input)
except ConnectionError:
    print("Cannot connect to MCP server")
except TimeoutError:
    print("Server took too long to respond")
```

---

## Testing MCP Server

### Manual Testing with curl

```bash
# Test server health
curl http://localhost:8002/mcp

# Test tool execution (if server supports direct HTTP calls)
curl -X POST http://localhost:8002/mcp/tools/get_stock_price \
  -H "Content-Type: application/json" \
  -d '{"ticker": "AAPL"}'
```

### Using MCP Inspector

```bash
# Install MCP inspector
npm install -g @modelcontextprotocol/inspector

# Test your server
mcp-inspector http://localhost:8002/mcp
```

---

## Example Output

```
============================================================
MCP Streamable HTTP Example
============================================================
Connecting to MCP server at: http://localhost:8002/mcp
Server provides tools: get_stock_price, get_dividend_date
============================================================

📊 View trace: https://platform.openai.com/traces/trace?trace_id=abc123...

============================================================
Example 1: Get Stock Price
============================================================
User: What is the current price of Apple stock (AAPL)?
Assistant: The current price of Apple (AAPL) is $178.32.

============================================================
Example 2: Get Dividend Date
============================================================
User: When is the next dividend payment date for Microsoft (MSFT)?
Assistant: Microsoft's next dividend payment is scheduled for March 15, 2024.

============================================================
✓ All examples completed successfully!
============================================================

---

## Additional Resources

- [MCP Documentation](https://modelcontextprotocol.io/)
- [OpenAI Agents MCP Guide](https://openai.github.io/openai-agents-python/mcp/)
- [MCP Servers Repository](https://github.com/modelcontextprotocol/servers)
- [Streamable HTTP Spec](https://spec.modelcontextprotocol.io/specification/architecture/#transports)

---

## Summary

This project demonstrates:
✓ Connecting to MCP server via Streamable HTTP
✓ Automatic tool discovery from MCP server
✓ Using external tools (stock prices, dividends)
✓ Real-world financial data integration
✓ Tracing and observability
✓ Error handling and troubleshooting

The MCP protocol enables standardized, reusable integrations between agents and external services!

