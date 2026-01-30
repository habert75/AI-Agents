# Session + Context: The Perfect Combination

This project demonstrates how **Session** and **Context** work together in the OpenAI Agent SDK to create powerful, stateful, multi-turn conversational agents.

## 🎯 The Synergy

### SESSION (RedisSession)
**What it does:** Stores conversation history (messages between user and agent)

**Key characteristics:**
- ✓ Persists across runs - enables multi-turn conversations
- ✓ Shared across multiple agent instances
- ✓ **Sent to the LLM** to maintain conversation continuity
- ✓ Think: "What did we TALK about?"

**Example use cases:**
- User: "What's the weather in San Francisco?"
- Agent: "It's 18°C and sunny"
- User: "What about tomorrow?" ← Session helps agent remember "San Francisco"

### CONTEXT (Local State)
**What it does:** Stores application state, user metadata, dependencies

**Key characteristics:**
- ✓ **NOT sent to the LLM** - purely local/server-side
- ✓ Enables tools to access databases, APIs, user info
- ✓ Mutable during execution
- ✓ Think: "Who is the user? What resources do we have?"

**Example use cases:**
- User tier (bronze/silver/gold) → determines discount eligibility
- Database connections → fetch user's order history
- Analytics → track tool usage, interaction counts
- Business logic → discount_applied, escalation flags

## 💡 How They Fill Each Other's Gaps

### Without SESSION
❌ Agent forgets previous conversation
❌ User must repeat information every turn
❌ No multi-turn context
❌ Poor user experience

### Without CONTEXT
❌ No access to user-specific data
❌ No business logic enforcement
❌ No database connections
❌ Everything must go through LLM (expensive & slow)
❌ No way to track state changes

### With BOTH
✅ Natural, stateful conversations (session)
✅ Personalized responses based on user data (context)
✅ Business logic enforcement (context)
✅ State management across turns (both)
✅ Efficient - context not sent to LLM
✅ Scalable, production-ready architecture

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                         USER INPUT                           │
└─────────────────────┬───────────────────────────────────────┘
                      │
                      ▼
┌─────────────────────────────────────────────────────────────┐
│                    AGENT + RUNNER                            │
│                                                               │
│  ┌────────────────────┐         ┌─────────────────────┐     │
│  │   SESSION (Redis)  │         │  CONTEXT (Local)    │     │
│  │                    │         │                     │     │
│  │ - Conversation     │         │ - user_id          │     │
│  │   history          │         │ - user_tier        │     │
│  │ - Sent to LLM      │         │ - order_history    │     │
│  │ - Persists across  │         │ - preferences      │     │
│  │   program restarts │         │ - tools_used       │     │
│  │                    │         │ - NOT sent to LLM  │     │
│  └────────┬───────────┘         └──────────┬──────────┘     │
│           │                                 │                │
│           │          ┌──────────────────┐  │                │
│           └─────────►│   LLM MODEL      │◄─┘                │
│                      │   (GPT-4, etc)   │                   │
│                      └────────┬─────────┘                   │
│                               │                              │
│                               ▼                              │
│                      ┌──────────────────┐                   │
│                      │  TOOL CALLS      │                   │
│                      │  (with Context)  │                   │
│                      └──────────────────┘                   │
└─────────────────────────────────────────────────────────────┘
                      │
                      ▼
┌─────────────────────────────────────────────────────────────┐
│                      AGENT RESPONSE                          │
└─────────────────────────────────────────────────────────────┘
```

## 🎭 Real-World Scenario

The example implements a **customer support agent** for an e-commerce platform:

### Business Requirements
1. **Multi-turn conversations** - customer shouldn't repeat themselves
2. **Personalized service** - different treatment based on user tier
3. **Access to order data** - fetch from database (simulated)
4. **Business logic** - discounts based on tier, escalation rules
5. **Analytics** - track tool usage, interaction counts

### How It's Solved

**SESSION handles:**
- "What's the status of my laptop stand order?"
  - Agent remembers the order was discussed earlier
- "How much was that discount code?"
  - Agent recalls the 20% discount offered 3 turns ago

**CONTEXT handles:**
- User tier = "silver" → max 20% discount
- Order history → fetch "ORD-003: Laptop Stand - Processing"
- Track analytics → 6 interactions, 4 unique tools used
- Business logic → discount_applied = True

## 🚀 Running the Example

### Prerequisites

1. **Redis server** (for session storage):
```bash
docker-compose up -d
```

2. **Python dependencies**:
```bash
uv venv
source .venv/bin/activate
uv sync
```

3. **OpenAI API key** (set in environment):
```bash
export OPENAI_API_KEY="your-key-here"
```

### Run the example

```bash
python script.py
```

### Expected Output

The script demonstrates:
1. **Turn 1**: Customer asks about orders → Agent fetches from context
2. **Turn 2**: Customer asks about "laptop stand" → Agent remembers from session
3. **Turn 3**: Customer requests discount → Agent checks tier in context
4. **Turn 4**: Customer updates preferences → Agent modifies context
5. **Turn 5**: Customer references earlier discount → Agent recalls from session
6. **Turn 6**: Customer asks for summary → Agent uses context analytics

After the conversation, you'll see a detailed analysis showing:
- What was stored in **session** (conversation history)
- What was tracked in **context** (user data, analytics)
- How they worked together

## 📊 Key Insights

### Information Flow

| Data Type | Stored In | Sent to LLM? | Persists? | Purpose |
|-----------|-----------|--------------|-----------|---------|
| Conversation messages | Session | ✅ Yes | ✅ Yes (Redis) | Enable multi-turn context |
| User identity | Context | ❌ No | ❌ No (runtime only) | Identify user |
| Order history | Context | ❌ No | ❌ No | Fetch from DB |
| Business logic flags | Context | ❌ No | ❌ No | Track state changes |
| Tool metadata | Context | ❌ No | ❌ No | Analytics & debugging |

### Cost & Performance

**Without Context (everything through LLM):**
- 💸 Higher token costs (sending user data in every message)
- 🐌 Slower (LLM must process more data)
- ❌ Less secure (sensitive data in prompts)

**With Context:**
- ✅ Lower costs (only conversation history sent)
- ✅ Faster (local lookups)
- ✅ More secure (sensitive data stays server-side)
- ✅ Better separation of concerns

## 🔧 Code Structure

```
script.py
├── CustomerSupportContext (dataclass)
│   ├── user_id, user_name, user_tier
│   ├── order_history (simulated DB)
│   ├── preferences (mutable)
│   └── analytics (tools_used, interaction_count)
│
├── Tools (using ToolContext[CustomerSupportContext])
│   ├── get_order_history() → accesses context.order_history
│   ├── check_order_status() → searches context.order_history
│   ├── apply_discount() → checks context.user_tier
│   ├── update_preference() → modifies context.preferences
│   ├── get_support_stats() → reads context analytics
│   └── escalate_to_human() → sets context.escalated_to_human
│
└── main()
    ├── Create context (user data)
    ├── Create session (Redis connection)
    ├── Create agent (with tools)
    └── Run multi-turn conversation
        ├── Pass session → conversation memory
        └── Pass context → user data & state
```

## 🎓 Learning Points

### 1. Session is for Conversation, Context is for State

```python
# Session stores: "User asked about laptop stand"
result = await Runner.run(
    agent,
    "What's the status?",  # Ambiguous without session!
    session=session,  # Agent knows "laptop stand" from history
    context=context   # Agent has access to order data
)
```

### 2. Context Enables Business Logic

```python
# Without context:
# Agent: "Here's a 50% discount!" ❌ (doesn't know user tier)

# With context:
# Agent checks context.user_tier == "silver"
# Agent: "Your tier allows max 20% discount" ✅
```

### 3. Session Persists, Context is Runtime

```python
# After program restart:
session = RedisSession.from_url("same_session_id")  # ✅ Conversation still there!
context = CustomerSupportContext(...)  # ❌ Must recreate (or fetch from DB)
```

### 4. Efficiency & Cost

```python
# Every Runner.run() call:
# - Session content → Sent to LLM (necessary for conversation)
# - Context content → NOT sent to LLM (saves tokens!)

# Example:
# - 10 orders in context.order_history
# - NOT sent to LLM until tool explicitly fetches them
# - Saves ~2000 tokens per turn!
```

## 🏆 Best Practices

1. **Use Session for conversation memory**
   - User messages, agent responses
   - Multi-turn context references

2. **Use Context for:**
   - User identity & metadata
   - Database connections
   - API clients
   - Business logic state
   - Analytics & tracking

3. **Don't put sensitive data in Session**
   - Session content goes to LLM
   - Use Context for sensitive user data
   - Tools fetch from Context when needed

4. **Make Context immutable where possible**
   - Only modify Context when state actually changes
   - Use analytics fields for tracking

5. **Use ToolContext for rich debugging**
   - Access to tool_name, tool_call_id, tool_arguments
   - Great for logging & audit trails

## 📚 Related Examples

- `3_agent_with_context/` - Context alone (no session)
- `4_agent_with_sessions/` - Session alone (no context)
- This example - **Both together** (recommended!)

## 🔗 Documentation

- [OpenAI Agents - Context](https://openai.github.io/openai-agents-python/context/)
- [OpenAI Agents - Sessions](https://openai.github.io/openai-agents-python/sessions/)

## 💼 Production Considerations

### Scalability
- ✅ Redis session scales horizontally
- ✅ Context per request (no shared state issues)
- ✅ Multiple agents can share same session

### Security
- ✅ Sensitive data in Context (not sent to LLM)
- ✅ Session can be encrypted in Redis
- ✅ User isolation via session_id

### Monitoring
- ✅ Track tool usage in Context
- ✅ Log session_id for debugging
- ✅ Analytics: interaction_count, tools_used, etc.

### Cost Optimization
- ✅ Only conversation history goes to LLM
- ✅ Large datasets stay in Context
- ✅ Fetch data on-demand via tools

---

**Key Takeaway:** Session and Context are complementary. Session handles the "conversation flow" while Context handles the "application state." Together, they enable production-ready, stateful, personalized conversational agents. 🚀
