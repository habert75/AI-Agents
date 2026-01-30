# Agent Visualization

This project demonstrates agent visualization using Graphviz to create structured graphical representations of agents and their relationships.

Documentation: https://openai.github.io/openai-agents-python/visualization/

---

## What is Agent Visualization?

Agent visualization generates **directed graphs** showing:
- **Agent structures** and their relationships
- **Tools** available to agents
- **Handoffs** between agents
- **MCP servers** providing external resources
- **Data flow** and control flow

This is useful for:
- Understanding complex agent architectures
- Debugging agent interactions
- Documentation and presentations
- System design and planning

---

## Installation

The visualization feature requires the optional `viz` dependency group:

```bash
# Activate virtual environment
source .venv/bin/activate

# Install with visualization support (already done)
uv add "openai-agents[viz]"

# This installs graphviz Python package
```

**System Requirements:**
You also need Graphviz system library installed:

```bash
# Ubuntu/Debian
sudo apt-get install graphviz

# macOS
brew install graphviz

# Windows
# Download from: https://graphviz.org/download/
```

---

## Scripts Overview

### script1_basic_visualization.py
**Basic Agent with Tools**

Demonstrates:
- Simple agent structure
- Multiple tools (weather, calculator, web search)
- Basic graph generation
- Saving graphs to files

Output: `agent_basic_graph.png`

```bash
python script1_basic_visualization.py
```

### script2_with_handoffs.py
**Agent with Handoffs**

Demonstrates:
- Triage agent pattern
- Multiple specialized sub-agents
- Agent-to-agent handoffs
- Hierarchical agent structure
- Tools on different agents

Output: `agent_handoffs_graph.png`

```bash
python script2_with_handoffs.py
```

### script3_with_mcp.py
**Complete Visualization with MCP Servers**

Demonstrates:
- Agents + Tools + Handoffs + MCP servers
- Complete agent ecosystem
- MCP server visualization
- Complex multi-layer architecture

Output: `agent_mcp_graph.png`

```bash
python script3_with_mcp.py
```

---

## Visualization Components

### Graph Elements

| Element | Appearance | Represents |
|---------|-----------|------------|
| **Agent** | Yellow rectangle | Agent node |
| **Tool** | Green ellipse | Function tool |
| **MCP Server** | Grey rectangle | External MCP server |
| **__start__** | Node | Entry point |
| **__end__** | Node | Termination point |

### Edge Types

| Edge Type | Appearance | Meaning |
|-----------|-----------|---------|
| **Solid arrow** | → | Agent handoff |
| **Dotted arrow** | ⋯> | Tool invocation |
| **Dashed arrow** | - -> | MCP server connection |

---

## Using draw_graph()

### Basic Usage

```python
from agents import Agent, function_tool
from agents.extensions.visualization import draw_graph

@function_tool
def my_tool(arg: str) -> str:
    return f"Result: {arg}"

agent = Agent(
    name="My Agent",
    instructions="...",
    tools=[my_tool]
)

# Display graph inline (Jupyter/IPython)
draw_graph(agent)
```

### Save to File

```python
# Save as PNG (default)
draw_graph(agent, filename="my_agent_graph")
# Creates: my_agent_graph.png

# Graphviz supports multiple formats
# The extension is automatically determined
```

### View in Separate Window

```python
# Open in default image viewer
draw_graph(agent).view()
```

### Complete Example with Everything

```python
from agents import Agent, function_tool
from agents.mcp.server import MCPServerStdio
from agents.extensions.visualization import draw_graph

# Define tools
@function_tool
def tool1(x: str) -> str:
    return x

@function_tool
def tool2(y: int) -> int:
    return y * 2

# Create sub-agents
agent_a = Agent(name="Agent A", instructions="Specialist A")
agent_b = Agent(name="Agent B", instructions="Specialist B")

# Create MCP server
mcp = MCPServerStdio(
    name="File Server",
    params={
        "command": "npx",
        "args": ["-y", "@modelcontextprotocol/server-filesystem", "./data"],
    },
)

# Create main agent
main_agent = Agent(
    name="Main Agent",
    instructions="Triage agent",
    tools=[tool1, tool2],
    handoffs=[agent_a, agent_b],
    mcp_servers=[mcp],
)

# Visualize
draw_graph(main_agent, filename="complete_agent")
```

---

## Understanding the Generated Graph

### Simple Agent Structure

```
┌──────────┐
│ __start__|
└─────┬────┘
      │
      ▼
┌──────────┐
│  Agent   │
└─────┬────┘
      │
      ├──⋯> tool1
      ├──⋯> tool2
      └──⋯> tool3
      │
      ▼
┌──────────┐
│  __end__ │
└──────────┘
```

### Agent with Handoffs

```
┌──────────┐
│ __start__|
└─────┬────┘
      │
      ▼
┌──────────┐
│  Triage  │
│  Agent   │
└─────┬────┘
      │
      ├───→ Agent A
      ├───→ Agent B
      └───→ Agent C
      │
      ▼
┌──────────┐
│  __end__ │
└──────────┘
```

### Complete Structure

```
┌──────────┐
│ __start__|
└─────┬────┘
      │
      ▼
┌──────────┐
│  Main    │
│  Agent   │
└─────┬────┘
      │
      ├───→ Sub-Agent A ──⋯> tool_a1
      │                  └──⋯> tool_a2
      ├───→ Sub-Agent B
      ├──⋯> main_tool
      └──- -> MCP Server
      │
      ▼
┌──────────┐
│  __end__ │
└──────────┘
```

---

## Use Cases

### 1. Documentation
Generate diagrams for:
- Technical documentation
- Architecture overviews
- Team onboarding
- Stakeholder presentations

### 2. Debugging
Visualize to:
- Understand agent flow
- Identify missing connections
- Verify handoff logic
- Check tool assignments

### 3. Design & Planning
Use visualization to:
- Plan agent architectures
- Design handoff strategies
- Organize tools by agent
- Structure MCP integrations

### 4. System Analysis
Analyze:
- Agent complexity
- Tool distribution
- Handoff patterns
- Resource dependencies

---

## Common Patterns

### Pattern 1: Single Agent with Tools

```python
agent = Agent(
    name="Worker",
    tools=[tool1, tool2, tool3]
)
```

**When to use:** Simple, self-contained tasks

### Pattern 2: Triage with Handoffs

```python
triage = Agent(
    name="Triage",
    handoffs=[specialist_a, specialist_b, specialist_c]
)
```

**When to use:** Route requests to specialized agents

### Pattern 3: Hierarchical Structure

```python
main = Agent(
    name="Main",
    tools=[common_tool],
    handoffs=[
        Agent(name="A", tools=[tool_a]),
        Agent(name="B", tools=[tool_b]),
    ]
)
```

**When to use:** Complex workflows with specialization

### Pattern 4: MCP Integration

```python
agent = Agent(
    name="Agent",
    tools=[custom_tool],
    mcp_servers=[filesystem_mcp, api_mcp]
)
```

**When to use:** External system integration

---

## Customization Options

### Graph Attributes

The `draw_graph()` function uses Graphviz under the hood. You can customize:

```python
# Default behavior - display inline
graph = draw_graph(agent)

# Save to file
draw_graph(agent, filename="my_graph")

# View in separate window
draw_graph(agent).view()

# Get the Graphviz object for further customization
graph_obj = draw_graph(agent)
# graph_obj is a graphviz.Digraph object
# You can further customize it using Graphviz API
```

### Output Formats

Graphviz supports multiple output formats:
- PNG (default)
- PDF
- SVG
- DOT (source)

The format is determined by the filename extension or can be set programmatically on the Graphviz object.

---

## Troubleshooting

### Graph Not Displaying

**Issue:** Graph doesn't appear when running script

**Solutions:**
1. Install system Graphviz: `sudo apt-get install graphviz`
2. Use `.view()` to open in separate window
3. Save to file and open manually: `filename="graph"`

### MCP Servers Not Showing

**Issue:** MCP server boxes missing in visualization

**Solution:**
- Upgrade to latest openai-agents: `uv add "openai-agents[viz]" --upgrade`
- MCP visualization added in v0.2.8+

### Import Error

**Issue:** `ModuleNotFoundError: No module named 'graphviz'`

**Solution:**
```bash
uv add "openai-agents[viz]"
```

### Graphviz ExecutableNotFound

**Issue:** `graphviz.backend.execute.ExecutableNotFound`

**Solution:**
Install system Graphviz package (not just Python package):
```bash
# Ubuntu/Debian
sudo apt-get install graphviz

# macOS
brew install graphviz
```

---

## Examples Output

### Basic Agent Graph
```
__start__
    ↓
┌─────────────────┐
│   Assistant     │  (yellow)
└─────────────────┘
    ↓
    ├──⋯> get_weather        (green)
    ├──⋯> calculate_sum      (green)
    └──⋯> search_web         (green)
    ↓
__end__
```

### Handoff Graph
```
__start__
    ↓
┌─────────────────┐
│  Triage Agent   │  (yellow)
└─────────────────┘
    ↓
    ├───→ Spanish Agent      (yellow)
    ├───→ French Agent       (yellow)
    ├───→ English Agent      (yellow)
    └──⋯> get_weather        (green)
    ↓
__end__
```

### Complete Graph
```
__start__
    ↓
┌─────────────────┐
│  Triage Agent   │  (yellow)
└─────────────────┘
    ↓
    ├───→ Spanish Agent      (yellow)
    ├───→ English Agent      (yellow)
    ├──⋯> get_weather        (green)
    ├──⋯> calculate_distance (green)
    ├──- -> Filesystem Server (grey)
    └──- -> Weather API Server (grey)
    ↓
__end__
```

---

## Best Practices

### 1. Keep Graphs Readable
- Limit tools per agent (5-10 max)
- Use meaningful agent names
- Organize handoffs logically

### 2. Document Purpose
- Add comments in code
- Use descriptive tool names
- Clear agent instructions

### 3. Version Control
- Commit generated PNGs
- Update when architecture changes
- Include in PR descriptions

### 4. Regular Updates
- Regenerate after changes
- Verify handoff accuracy
- Check tool assignments

---

## Advanced Topics

### Programmatic Graph Analysis

```python
# Get the Graphviz object
graph = draw_graph(agent)

# Access graph source
print(graph.source)

# Customize appearance
graph.attr(rankdir='LR')  # Left to right layout
graph.attr('node', shape='box', style='rounded')

# Render to different formats
graph.render('output', format='pdf')
graph.render('output', format='svg')
```

### Embedding in Documentation

```python
# Generate SVG for web embedding
graph = draw_graph(agent)
graph.render('agent_diagram', format='svg')

# Use in Markdown
# ![Agent Diagram](agent_diagram.svg)
```

### Automated Documentation

```python
# Generate graphs for all agents
agents = [agent1, agent2, agent3]
for i, agent in enumerate(agents):
    draw_graph(agent, filename=f"agent_{i}_graph")
```

---

## Comparison: Visualization vs Tracing

| Feature | Visualization | Tracing |
|---------|--------------|---------|
| **Purpose** | Show structure | Show execution |
| **When** | Design time | Runtime |
| **Output** | Static graph | Execution log |
| **Shows** | Architecture | Behavior |
| **Tool** | draw_graph() | trace() |
| **Format** | PNG/SVG/PDF | JSON/Logs |

**Use both together:**
- Visualization: Design and document architecture
- Tracing: Debug and optimize execution

---

## Additional Resources

- [Official Visualization Docs](https://openai.github.io/openai-agents-python/visualization/)
- [Graphviz Documentation](https://graphviz.org/documentation/)
- [MCP Documentation](https://openai.github.io/openai-agents-python/mcp/)
- [Handoffs Guide](https://openai.github.io/openai-agents-python/handoffs/)
- [Agent Examples](https://openai.github.io/openai-agents-python/examples/)

---

## Summary

Agent visualization with `draw_graph()` provides:

✓ **Visual understanding** of agent architecture
✓ **Clear documentation** of system structure
✓ **Debug assistance** for complex setups
✓ **Design validation** before implementation
✓ **Team communication** via diagrams
✓ **Architecture planning** for new features

The visualization shows:
- **Agents** (yellow boxes)
- **Tools** (green ellipses)
- **MCP Servers** (grey boxes)
- **Handoffs** (solid arrows)
- **Tool calls** (dotted arrows)
- **MCP connections** (dashed arrows)

Use it to understand, document, and communicate your agent systems!
