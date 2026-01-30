# Simplest Agent with Tools

This project demonstrates how to use various tools with OpenAI Agents SDK.

## Documentation
https://openai.github.io/openai-agents-python/tools/

## Scripts

### script1a_web_search_tool.py - WebSearchTool

Demonstrates the built-in WebSearchTool for real-time web searches.

**Tool:** `WebSearchTool`

**Examples:**
1. Current events and developments
2. Factual information lookup
3. Recent news retrieval

**Run:**
```bash
python script1a_web_search_tool.py
```

**Key Features:**
- ✓ Access to real-time web information
- ✓ Up-to-date facts and current events
- ✓ Automatically retrieves web content

---

### script1b_code_interpreter_tool.py - CodeInterpreterTool

Demonstrates the built-in CodeInterpreterTool for Python code execution.

**Tool:** `CodeInterpreterTool`

**Examples:**
1. Mathematical calculations (Fibonacci)
2. Data analysis (Prime numbers)
3. Statistical calculations (mean, median, std)
4. Complex algorithms (sorting)

**Run:**
```bash
python script1b_code_interpreter_tool.py
```

**Key Features:**
- ✓ Safe Python code execution in sandbox
- ✓ Perfect for calculations and data analysis
- ✓ Execute complex algorithms

---

### script1c_combined_tools.py - Combined Tools

Demonstrates using WebSearchTool and CodeInterpreterTool together.

**Tools:** `WebSearchTool` + `CodeInterpreterTool`

**Examples:**
1. Research + Calculate (Bitcoin price calculation)
2. Find data + Analyze (City populations)
3. Research + Process (Exchange rates)
4. Complex workflow (Building heights)

**Run:**
```bash
python script1c_combined_tools.py
```

**Key Features:**
- ✓ Solve complex problems requiring multiple capabilities
- ✓ Research online data and process it computationally
- ✓ Agent intelligently chooses the right tool
- ✓ Tool chaining for powerful workflows

---

### script2_custom_tools.py - Custom Tools (Stock Market)

Demonstrates how to create custom tools using the `@function_tool` decorator with real-world data integration.

**Tools Created:**
- `get_stock_price` - Get current stock price using Yahoo Finance
- `get_dividend_date` - Get dividend payment date and yield

**Examples:**
1. Get stock price (Apple - AAPL)
2. Get dividend date (Microsoft - MSFT)
3. Compare multiple stocks (AAPL, MSFT, GOOGL)
4. Combined analysis (price + dividend for JNJ)

**Run:**
```bash
python script2_custom_tools.py
```

**Key Features:**
- ✓ Easy tool definition with `@function_tool`
- ✓ Integration with real data sources (yfinance)
- ✓ Type hints define parameter types
- ✓ Docstrings become tool descriptions
- ✓ Error handling for robust operations
- ✓ Returns structured data (dictionaries)

**Tool Definition Pattern:**
```python
@function_tool
def get_stock_price(ticker: str) -> dict:
    """Get the current stock price.

    Args:
        ticker: Stock ticker symbol (e.g., "AAPL")

    Returns:
        Dictionary with ticker and price information
    """
    ticker_info = yf.Ticker(ticker).info
    current_price = ticker_info.get("currentPrice")
    return {"ticker": ticker, "current_price": current_price}
```

**Dependencies:**
- yfinance (automatically installed with the project)

---

### script3_computer_use.py - Computer Use Tool (Browser Automation)

Demonstrates browser automation using the Computer Use tool with Playwright. This is a complete implementation matching the official OpenAI example.

**Capabilities:**
- Browser automation with visual understanding
- Mouse control (click, double-click, scroll, drag)
- Keyboard input (type, keypress)
- Screenshot capture
- Web page navigation

**Example Task:**
- Search for SF sports news and summarize results

**Run:**
```bash
# First install Playwright browsers (one-time setup)
playwright install

# Then run the script
python script3_computer_use.py
```

**Implementation Details:**
- `LocalPlaywrightComputer` class extends `AsyncComputer`
- Opens a browser window (non-headless mode)
- Default resolution: 1024x768
- Starts at: https://www.bing.com
- Uses `computer-use-preview` model

**Key Features:**
- ✓ Browser automation with Playwright
- ✓ Visual understanding of web pages
- ✓ Complete mouse and keyboard control
- ✓ Screenshot capability
- ✓ Drag and drop support

**Important Notes:**
- ⚠️ Requires `computer-use-preview` model
- ⚠️ Playwright must be installed: `uv add playwright`
- ⚠️ Browser opens in visible mode (not headless)
- ⚠️ Uses `truncation="auto"` for model settings

**Dependencies:**
- playwright (automatically installed with the project)

**Reference:**
- [Computer Use Example](https://github.com/openai/openai-agents-python/blob/main/examples/tools/computer_use.py)
- [OpenAI Computer Use Guide](https://platform.openai.com/docs/guides/tools-computer-use)

---

## Setup

```bash
# Activate virtual environment
source .venv/bin/activate

# Set your OpenAI API key
export OPENAI_API_KEY="your-api-key-here"

# Run any script
python script1a_web_search_tool.py
python script1b_code_interpreter_tool.py
python script1c_combined_tools.py
python script2_custom_tools.py
python script3_computer_use.py
```

## Tool Types Comparison

| Tool Type | Setup Effort | Flexibility | Use Case |
|-----------|-------------|-------------|----------|
| **Predefined Tools** | None | Limited | Quick start, common tasks |
| **Custom Tools** | Low | High | Business logic, custom operations |
| **Computer Use** | Medium | Very High | GUI automation, testing |

## Best Practices

1. **Tool Descriptions**: Write clear, detailed docstrings - they guide the AI
2. **Type Hints**: Always use type hints for better tool understanding
3. **Error Handling**: Implement proper error handling in custom tools
4. **Parameter Validation**: Validate inputs before processing
5. **Return Values**: Return structured data when possible
6. **Security**: Be cautious with tools that access external systems

## Next Steps

- Combine multiple tool types in a single agent
- Create domain-specific tool suites
- Implement tool error handling and retry logic
- Build tools that interact with APIs and databases
