# Agent with Context

This project demonstrates context management in the OpenAI Agents SDK.

Documentation: https://openai.github.io/openai-agents-python/context/

## Understanding Context

There are **two types of context** in agent systems:

### 1. Local Context
- Context available **locally to your code**
- Data and dependencies that tools, hooks, and callbacks need
- **NOT sent to the LLM** - purely local state
- Accessed via `RunContextWrapper[T]` or `ToolContext[T]`

### 2. Agent/LLM Context
- Context available **to the LLM**
- Information the language model sees when generating responses
- Part of the conversation history and system prompt
- Methods: dynamic instructions, input injection, tools, retrieval

---

## Scripts Overview

### script1_local_context.py
**Basic Local Context with RunContextWrapper**

Demonstrates:
- Creating context objects with dataclasses
- Passing context to `Runner.run()`
- Accessing context in tools via `RunContextWrapper[T]`
- Type-safe agent definition with `Agent[T]`
- Modifying context during execution
- Sharing state across multiple tool calls

Key Concepts:
```python
@dataclass
class UserInfo:
    name: str
    uid: int
    preferences: dict

@function_tool
async def my_tool(wrapper: RunContextWrapper[UserInfo]) -> str:
    # Access context
    user = wrapper.context
    return f"Hello {user.name}"

# Type-safe agent
agent = Agent[UserInfo](
    name="Assistant",
    tools=[my_tool]
)

# Pass context to runner
result = await Runner.run(
    starting_agent=agent,
    input="...",
    context=user_info
)
```

---

### script2_tool_context.py
**Advanced: ToolContext with Metadata**

Demonstrates:
- Using `ToolContext[T]` for tool metadata access
- Accessing tool name, call ID, and arguments
- Debugging and logging tool executions
- Audit trails and observability
- Works with both dataclasses and Pydantic models

Key Concepts:
```python
from agents.tool_context import ToolContext

@function_tool
def my_tool(ctx: ToolContext[MyContext], arg: str) -> str:
    # Access context
    print(f"User: {ctx.context.user_id}")

    # Access tool metadata
    print(f"Tool name: {ctx.tool_name}")
    print(f"Call ID: {ctx.tool_call_id}")
    print(f"Arguments: {ctx.tool_arguments}")

    return "Done"
```

**When to use ToolContext:**
- Need tool execution metadata
- Building audit logs
- Debugging and monitoring
- Tracking tool call chains

---

### script3_dynamic_instructions.py
**Agent/LLM Context with Dynamic Instructions**

Demonstrates:
- Dynamic instructions using functions
- Context-aware system prompts
- Role-based access control
- Personalization (user names, preferences)
- Temporal context (current date/time)
- Dynamic input injection

Key Concepts:
```python
def create_instructions(ctx: RunContextWrapper[UserContext]) -> str:
    """Generate instructions based on context."""
    return f"""You are a helpful assistant.

Current user: {ctx.context.name}
Access level: {ctx.context.access_level}
Date: {ctx.context.current_date}
"""

agent = Agent[UserContext](
    name="Assistant",
    instructions=create_instructions,  # Function, not string!
    tools=[...]
)
```

**This context IS sent to the LLM** as part of the system prompt.

Use cases:
- User personalization
- Role-based permissions
- Temporal context (date/time)
- Session-specific information

---

### script4_dependencies.py
**Context with Dependencies**

Demonstrates:
- Dependency injection pattern
- Sharing database connections
- Centralized logging
- API clients and external services
- Configuration management
- Helper functions and utilities

Key Concepts:
```python
@dataclass
class AppContext:
    logger: AgentLogger
    data_fetcher: DataFetcher
    db_client: DatabaseClient
    config: AppConfig

@function_tool
async def my_tool(wrapper: RunContextWrapper[AppContext]) -> str:
    ctx = wrapper.context

    # Use logger
    ctx.logger.info("Tool called")

    # Use data fetcher
    data = await ctx.data_fetcher.fetch_users()

    # Use DB client
    result = await ctx.db_client.query("SELECT ...")

    return str(result)
```

**Benefits:**
- Clean dependency injection
- Shared resources (connections, clients)
- Easy testing with mocks
- Separation of concerns
- Configuration management

---

## Context Type Comparison

| Feature | RunContextWrapper | ToolContext |
|---------|------------------|-------------|
| Access to context object | ✅ | ✅ |
| Type safety | ✅ | ✅ |
| Tool name | ❌ | ✅ |
| Tool call ID | ❌ | ✅ |
| Tool arguments | ❌ | ✅ |
| Use case | General context | Debugging/logging |

---

## Best Practices

### Local Context (NOT sent to LLM)
**Use for:**
- User IDs, session info
- Database connections
- API clients
- Loggers
- Configuration
- Helper functions
- Mutable state

**Example:** `wrapper.context.db_client.query(...)`

### Agent/LLM Context (SENT to LLM)
**Use for:**
- User personalization
- Role-based instructions
- Current date/time
- System status
- General guidelines

**Example:** Dynamic instructions with user name and preferences

---

## Running the Examples

```bash
# Activate virtual environment
source .venv/bin/activate

# Run any script
python script1_local_context.py
python script2_tool_context.py
python script3_dynamic_instructions.py
python script4_dependencies.py
```

---

## Key Takeaways

1. **Every agent run must use the same context type** - this is enforced by type checking
2. **Local context is NOT sent to LLM** - use for dependencies and local state
3. **Agent/LLM context IS sent to LLM** - use dynamic instructions or input injection
4. **Use dataclasses or Pydantic** for type-safe context objects
5. **Use `Agent[T]` generic** for compile-time type checking
6. **ToolContext extends RunContextWrapper** with tool metadata
7. **Context can be mutable** - update it during execution
8. **Great for dependency injection** - pass loggers, DB clients, etc.

---

## Additional Resources

- [Official Context Documentation](https://openai.github.io/openai-agents-python/context/)
- [RunContextWrapper Reference](https://openai.github.io/openai-agents-python/ref/run_context/)
- [ToolContext Reference](https://openai.github.io/openai-agents-python/ref/tool_context/)
