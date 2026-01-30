# Agent Handoffs - OpenAI Agent SDK

Complete demonstration of agent handoff patterns using the OpenAI Agent SDK. Handoffs enable agents to delegate tasks to other specialized agents, creating sophisticated multi-agent systems.

## What are Handoffs?

A **handoff** is when an agent delegates a task to another agent. This is a fundamental pattern for building complex agent systems where different agents have different specializations, tools, or contexts.

### Key Concept

Instead of building one monolithic agent that tries to do everything, you create specialized agents and use handoffs to route tasks to the right expert.

```
Generalist Agent → decides → Handoff → Specialist Agent
```

## Documentation

- [OpenAI Agent SDK Handoffs Reference](https://openai.github.io/openai-agents-python/ref/handoffs/)
- [GitHub Examples](https://github.com/openai/openai-agents-python/tree/main/examples/handoffs)

## Examples in this Directory

### 1. Basic Handoff (`1_basic_handoff.py`)

**Pattern**: Triage agent routing to specialized support agents

**Demonstrates**:
- Creating a triage agent with multiple handoff targets
- Automatic routing based on request content
- Different specialized agents with their own tools
- Context preservation across handoffs

**Use Case**: Customer support system (billing, technical, account management)

```python
triage_agent = Agent(
    name="Triage Agent",
    instructions="Route customers to the right specialist...",
    handoffs=[billing_agent, technical_agent, account_agent]
)
```

**Run it**:
```bash
cd Version_2/8_OpenAI_Agent_SDK/6_handoffs
python 1_basic_handoff.py
```

---

### 2. Handoff with Message Filtering (`2_handoff_with_filtering.py`)

**Pattern**: Filter conversation history during handoff

**Demonstrates**:
- Custom input filters to control what context is passed
- Removing sensitive data before delegation
- Built-in filters (`handoff_filters.remove_all_tools()`)
- Context reduction for token efficiency

**Use Case**: Security-sensitive workflows where later agents shouldn't see sensitive data

```python
def privacy_filter(handoff_data: HandoffInputData) -> HandoffInputData:
    # Remove sensitive tool calls and data
    filtered_data = handoff_filters.remove_all_tools(handoff_data)
    # Keep only recent messages
    history = handoff_data.input_history[-2:]
    return HandoffInputData(input_history=history, ...)

agent_with_filtering = Agent(
    handoffs=[handoff(support_agent, input_filter=privacy_filter)]
)
```

**Run it**:
```bash
python 2_handoff_with_filtering.py
```

---

### 3. Conditional Handoff (`3_conditional_handoff.py`)

**Pattern**: Enable/disable handoffs based on runtime conditions

**Demonstrates**:
- Dynamic handoff availability using `is_enabled` parameter
- Business hours checking
- User tier-based routing (premium vs basic)
- Feature flag integration
- Graceful handling when handoffs aren't available

**Use Case**: Business logic routing (hours, permissions, A/B testing, load balancing)

```python
def can_handoff_to_premium(context) -> bool:
    return user.tier == "premium" and FEATURE_FLAGS["premium_support"]

router_agent = Agent(
    handoffs=[
        handoff(premium_agent, is_enabled=can_handoff_to_premium),
        handoff(human_agent, is_enabled=is_business_hours),
        basic_agent  # Always available
    ]
)
```

**Run it**:
```bash
python 3_conditional_handoff.py
```

---

### 4. Multi-Level Handoff (`4_multilevel_handoff.py`)

**Pattern**: Hierarchical agent delegation (L1 → L2 → L3)

**Demonstrates**:
- Multiple tiers of specialization
- Progressive delegation through levels
- Organizational hierarchy modeling
- Domain separation at each level

**Use Case**: Enterprise support systems, hospital routing, organizational workflows

```
L1: Triage Agent
     ├─> L2: Technical Dept → L3: Network Specialist
     │                      └─> L3: Database Specialist
     └─> L2: Business Dept → L3: Sales Specialist
                           └─> L3: Marketing Specialist
```

**Run it**:
```bash
python 4_multilevel_handoff.py
```

---

### 5. Handoff with Input Schema (`5_handoff_with_input_schema.py`)

**Pattern**: Structured data validation during handoffs

**Demonstrates**:
- JSON schema definition for handoff inputs
- Required fields and type validation
- Data completeness checking
- Email format validation
- Min/max constraints

**Use Case**: Booking systems, forms, structured workflows, API integrations

```python
booking_schema = {
    "type": "object",
    "properties": {
        "hotel_id": {"type": "string"},
        "check_in": {"type": "string"},
        "guests": {"type": "integer", "minimum": 1},
        "email": {"type": "string", "format": "email"}
    },
    "required": ["hotel_id", "check_in", "guests", "email"]
}

inquiry_agent = Agent(
    handoffs=[
        handoff(
            booking_agent,
            tool_name="create_booking",
            input_json_schema=booking_schema
        )
    ]
)
```

**Run it**:
```bash
python 5_handoff_with_input_schema.py
```

---

## Core Handoff API

### Basic Handoff

The simplest way to add a handoff:

```python
agent_a = Agent(
    name="Agent A",
    handoffs=[agent_b, agent_c]  # Can handoff to B or C
)
```

### Advanced Handoff with `handoff()` Function

For more control, use the `handoff()` helper:

```python
from agents import handoff

agent_a = Agent(
    handoffs=[
        handoff(
            agent_b,
            tool_name="escalate_to_specialist",
            tool_description="Escalate to technical specialist",
            input_filter=my_filter_function,
            input_json_schema=my_schema,
            is_enabled=lambda ctx: check_availability(),
        )
    ]
)
```

### Handoff Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `agent` | `Agent` | Target agent for handoff |
| `tool_name` | `str` | Optional custom name for handoff tool |
| `tool_description` | `str` | Optional description shown to sending agent |
| `input_filter` | `callable` | Function to filter/transform context |
| `input_json_schema` | `dict` | JSON schema to validate handoff input |
| `is_enabled` | `bool\|callable` | Control when handoff is available |

### HandoffInputData

When using `input_filter`, you work with `HandoffInputData`:

```python
from agents import HandoffInputData

def my_filter(data: HandoffInputData) -> HandoffInputData:
    return HandoffInputData(
        input_history=data.input_history[-5:],  # Last 5 messages
        pre_handoff_items=tuple(data.pre_handoff_items),
        new_items=tuple(data.new_items),
    )
```

Fields:
- `input_history`: Previous conversation messages
- `pre_handoff_items`: Items generated before handoff invocation
- `new_items`: Current turn's items
- `run_context`: Execution context at handoff time

## Common Patterns

### 1. Triage/Router Pattern
One agent routes to multiple specialists based on request type.
- **Example**: `1_basic_handoff.py`
- **When**: You have multiple domains and need intelligent routing

### 2. Sequential Handoff Pattern
Agent A → Agent B → Agent C (pipeline)
- **Example**: `5_handoff_with_input_schema.py` (inquiry → booking → confirmation)
- **When**: Multi-step workflows with clear stages

### 3. Hierarchical Pattern
Multiple levels of specialization (L1 → L2 → L3)
- **Example**: `4_multilevel_handoff.py`
- **When**: Complex organizational structures

### 4. Conditional Pattern
Handoffs available only under certain conditions
- **Example**: `3_conditional_handoff.py`
- **When**: Business hours, user permissions, feature flags

### 5. Privacy-Preserving Pattern
Filter sensitive data before handoff
- **Example**: `2_handoff_with_filtering.py`
- **When**: Security/compliance requirements

## Best Practices

### 1. Clear Instructions
Give each agent clear instructions about:
- What they specialize in
- When to handoff vs handle themselves
- What handoff targets are available

```python
agent = Agent(
    instructions=(
        "You are a billing specialist. Handle billing questions. "
        "For technical issues, handoff to Technical Agent. "
        "For account changes, handoff to Account Agent."
    )
)
```

### 2. Descriptive Handoff Names
Use clear tool names and descriptions:

```python
handoff(
    premium_agent,
    tool_name="escalate_to_premium_support",
    tool_description="Escalate to premium support agent for VIP customers"
)
```

### 3. Filter Sensitive Data
Always filter when passing sensitive information:

```python
def privacy_filter(data: HandoffInputData) -> HandoffInputData:
    # Remove tool calls with sensitive data
    filtered = handoff_filters.remove_all_tools(data)
    # Keep only recent messages
    return HandoffInputData(input_history=filtered.input_history[-3:], ...)
```

### 4. Use Input Schemas for Structured Data
When handoffs need specific data, define a schema:

```python
schema = {
    "type": "object",
    "properties": {...},
    "required": ["field1", "field2"]
}
handoff(agent, input_json_schema=schema)
```

### 5. Handle Conditional Availability Gracefully
When using `is_enabled`, make sure the agent can explain why a handoff isn't available:

```python
agent = Agent(
    instructions=(
        "Route to specialists when available. "
        "If human agent is unavailable (outside business hours), "
        "explain this to the user and offer alternatives."
    )
)
```

## Advanced Topics

### History Management

The SDK provides utilities for managing conversation history:

```python
from agents import nest_handoff_history, default_handoff_history_mapper

# Summarize history before handoff
# (automatically handled by SDK, but can be customized)
```

### Built-in Filters

```python
from agents.extensions import handoff_filters

# Remove all tool calls from history
filtered = handoff_filters.remove_all_tools(handoff_data)
```

### Custom Handoff Behavior

For advanced use cases, you can use `on_invoke_handoff` callback:

```python
def custom_handoff_behavior(data: HandoffInputData):
    # Custom logic when handoff is invoked
    print(f"Handing off with {len(data.input_history)} messages")

handoff(agent, on_invoke_handoff=custom_handoff_behavior)
```

## Troubleshooting

### Agent Not Handing Off
- Check agent instructions mention when to handoff
- Verify handoff is enabled (check `is_enabled` condition)
- Ensure handoff description is clear

### Too Much Context Passed
- Use `input_filter` to reduce conversation history
- Filter out irrelevant tool calls with `handoff_filters.remove_all_tools()`

### Missing Required Data
- Define `input_json_schema` with required fields
- Update agent instructions to collect all needed data before handoff

### Handoff Chain Too Deep
- Consider flattening hierarchy if going more than 3-4 levels deep
- Ensure each level adds clear value

## Running the Examples

### Prerequisites

```bash
# Install uv (fast Python package installer) if you don't have it
# https://github.com/astral-sh/uv
curl -LsSf https://astral.sh/uv/install.sh | sh

# Install dependencies from pyproject.toml
uv sync

# Or install manually
uv pip install openai-agents-python python-dotenv

# Set up .env file with OpenAI API key
echo "OPENAI_API_KEY=your_key_here" > .env
```

### Run Individual Examples

```bash
# Basic handoff
uv run python 1_basic_handoff.py

# With filtering
uv run python 2_handoff_with_filtering.py

# Conditional
uv run python 3_conditional_handoff.py

# Multi-level
uv run python 4_multilevel_handoff.py

# With schema
uv run python 5_handoff_with_input_schema.py

# Visualization
uv run python 6_visualize_handoffs.py
```

### Run All Examples

```bash
for script in *.py; do
    echo "Running $script..."
    uv run python "$script"
    echo "---"
done
```

## Key Takeaways

1. **Handoffs enable specialization**: Break complex systems into focused agents
2. **Control context**: Use filters to manage what's passed between agents
3. **Conditional routing**: Enable/disable handoffs based on business logic
4. **Structured data**: Use schemas for workflows needing specific inputs
5. **Hierarchies work**: Multi-level handoffs model real organizational structures

## Further Learning

- [Multi-Agent Patterns](../3_multi_agents/) - See how handoffs compare to other multi-agent approaches
- [Workflow Patterns](../5_workflow/) - Combine handoffs with structured workflows
- [Agent Visualization](../4_agent_visualization/) - Visualize handoff relationships

## Contributing

Found an issue or want to add more examples? Please open an issue or PR!

---

**Happy Building!** 🚀
