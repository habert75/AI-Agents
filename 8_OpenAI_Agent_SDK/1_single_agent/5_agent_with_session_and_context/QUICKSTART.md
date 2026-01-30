# Quick Start Guide

Get the Session + Context example running in under 5 minutes!

## Prerequisites

- Python 3.12+
- `uv` package manager
- Docker (for Redis)
- OpenAI API key

## Step 1: Start Redis

```bash
# Start Redis in background
docker-compose up -d

# Verify it's running
docker ps
# Should see: agent-redis container running on port 6379
```

## Step 2: Install Dependencies

```bash
# Create virtual environment
uv venv

# Activate it
source .venv/bin/activate  # Linux/Mac
# or
.venv\Scripts\activate     # Windows

# Install dependencies
uv sync
```

## Step 3: Set OpenAI API Key

```bash
export OPENAI_API_KEY="sk-your-key-here"
```

Or create a `.env` file:
```
OPENAI_API_KEY=sk-your-key-here
```

## Step 4: Run the Example

```bash
python script.py
```

## What to Expect

You'll see a **6-turn conversation** demonstrating:

1. ✅ **Turn 1**: Get order history (Context provides data)
2. ✅ **Turn 2**: Ask about specific order (Session remembers "laptop stand")
3. ✅ **Turn 3**: Request discount (Context enforces tier limits)
4. ✅ **Turn 4**: Update preferences (Context modified)
5. ✅ **Turn 5**: Reference earlier discount (Session remembers)
6. ✅ **Turn 6**: Get session stats (Context analytics)

Followed by detailed analysis showing:
- What was stored in **Session** (conversation)
- What was tracked in **Context** (user data)
- How they worked together

## Understanding the Output

### Session Messages
```
📝 SESSION (Redis) stored:
   - Total messages in conversation: 14
   - Messages persist across runs
   - LLM sees the conversation history
```

Session contains the back-and-forth dialogue.

### Context State
```
🗄️ CONTEXT (Local State) tracked:
   - User: Alice Johnson (ID: CUST-12345)
   - Tier: silver
   - Orders: 3
   - Tools used: 5 unique tools
   - Interactions: 7
   - Discount applied: True
```

Context contains the business data and state changes.

## Common Issues

### Issue: "Redis connection refused"

**Solution:**
```bash
docker-compose up -d
docker ps  # Verify container is running
```

### Issue: "ModuleNotFoundError: No module named 'agents'"

**Solution:**
```bash
uv sync  # Make sure dependencies are installed
```

### Issue: "OpenAI API key not found"

**Solution:**
```bash
export OPENAI_API_KEY="your-key"
# or
echo 'OPENAI_API_KEY=your-key' > .env
```

## Customize the Example

### Change User Data
Edit in `script.py` line ~115:
```python
customer_context = CustomerSupportContext(
    user_id="YOUR-ID",
    user_name="Your Name",
    user_tier="gold",  # bronze, silver, gold
    # ... add more orders
)
```

### Change Session ID
Edit in `script.py` line ~142:
```python
session_id = "your_custom_session_id"
```

### Add More Tools
Create a new tool:
```python
@function_tool
def your_new_tool(
    ctx: ToolContext[CustomerSupportContext],
    param: Annotated[str, "Description"]
) -> str:
    """Tool description."""
    ctx.context.tools_used.append(ctx.tool_name)
    # Your logic here
    return "Result"
```

Add to agent:
```python
agent = Agent[CustomerSupportContext](
    tools=[
        # ... existing tools
        your_new_tool,
    ]
)
```

## Next Steps

1. **Read the full README.md** - Comprehensive explanation of concepts
2. **Read COMPARISON.md** - Visual comparison of approaches
3. **Modify the script** - Try different scenarios
4. **Build your own** - Use this as a template

## Clean Up

```bash
# Stop Redis
docker-compose down

# Remove Redis data (optional)
docker-compose down -v

# Deactivate virtual environment
deactivate
```

## Architecture Diagram

```
┌──────────────────────────────────────────────────┐
│                    USER                           │
└───────────────────┬──────────────────────────────┘
                    │
                    ▼
┌──────────────────────────────────────────────────┐
│              AGENT + RUNNER                       │
│                                                   │
│  ┌──────────────┐         ┌──────────────┐       │
│  │   SESSION    │         │   CONTEXT    │       │
│  │   (Redis)    │         │   (Local)    │       │
│  │              │         │              │       │
│  │ - Messages   │         │ - User data  │       │
│  │ - History    │         │ - Orders     │       │
│  │ - Sent to    │         │ - Tier       │       │
│  │   LLM ✓      │         │ - NOT sent   │       │
│  │              │         │   to LLM ✗   │       │
│  └──────┬───────┘         └──────┬───────┘       │
│         │                        │               │
│         └────────► LLM ◄─────────┘               │
│                     │                            │
│                     ▼                            │
│                  TOOLS                           │
│         (access Context for data)                │
└──────────────────────────────────────────────────┘
```

## Key Concepts

- **Session**: "What did we talk about?" (conversation memory)
- **Context**: "Who are you? What can I access?" (application state)
- **Together**: Production-ready conversational agents! 🚀

## Resources

- [Full README](./README.md) - Comprehensive documentation
- [Comparison Guide](./COMPARISON.md) - Visual comparisons
- [OpenAI Agents Docs](https://openai.github.io/openai-agents-python/)

---

**Ready?** Run `python script.py` and see the magic! ✨
