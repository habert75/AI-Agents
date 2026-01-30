# Session vs Context vs Both: A Visual Comparison

This document provides a side-by-side comparison to clearly show the advantages of using Session and Context together.

## 📊 Quick Comparison Table

| Feature | Session Only | Context Only | Session + Context |
|---------|--------------|--------------|-------------------|
| **Conversation memory** | ✅ Yes | ❌ No | ✅ Yes |
| **Multi-turn context** | ✅ Yes | ❌ No | ✅ Yes |
| **User-specific data** | ❌ Limited | ✅ Yes | ✅ Yes |
| **Business logic** | ❌ No | ✅ Yes | ✅ Yes |
| **Database access** | ❌ No | ✅ Yes | ✅ Yes |
| **Sent to LLM** | ✅ Yes | ❌ No | Partial (only session) |
| **Persists across runs** | ✅ Yes (Redis) | ❌ No | Partial (only session) |
| **Token cost** | 💸 Medium | 💸 Low | 💸 Low-Medium |
| **Production ready** | ⚠️ Limited | ⚠️ Limited | ✅ Yes |

## 🎭 Scenario Examples

### Scenario 1: Simple Question
**User:** "What's the weather in San Francisco?"

| Approach | Result | Why? |
|----------|--------|------|
| **Session only** | ✅ Works fine | Simple, stateless query |
| **Context only** | ✅ Works fine | No conversation history needed |
| **Both** | ✅ Works fine | Overkill for this case |

**Winner:** Any approach works ✨

---

### Scenario 2: Follow-up Question
**User:** "What's the weather in San Francisco?"
**Agent:** "It's 18°C and sunny"
**User:** "What about tomorrow?"

| Approach | Result | Why? |
|----------|--------|------|
| **Session only** | ✅ Agent knows "San Francisco" from history | Session provides context |
| **Context only** | ❌ Agent doesn't know what "tomorrow" refers to | No conversation memory |
| **Both** | ✅ Agent knows "San Francisco" from history | Session provides context |

**Winner:** Session (or Session + Context) 🏆

---

### Scenario 3: Personalized Service with Follow-up
**User:** "Can I get a discount?"
**Agent:** "Based on your Silver tier, you're eligible for 20% off"
**User:** "Great! Apply it to my last order"

| Approach | Result | Why? |
|----------|--------|------|
| **Session only** | ❌ Agent doesn't know user tier or orders | No access to user data |
| **Context only** | ⚠️ Agent can apply discount but forgets conversation | No memory of "20% off" promise |
| **Both** | ✅ Agent remembers discount AND has order data | Best of both worlds |

**Winner:** Session + Context 🏆🏆🏆

---

### Scenario 4: Complex Multi-turn Business Logic
**Turn 1:** "Show me my recent orders"
**Turn 2:** "What's the status of the laptop stand?"
**Turn 3:** "Can I get a discount on that?"
**Turn 4:** "Apply the discount code you gave me to my next purchase"

| Approach | Result | Why? |
|----------|--------|------|
| **Session only** | ❌ Can't fetch orders, can't apply discounts | No business logic |
| **Context only** | ❌ Loses track after Turn 2 | Doesn't remember "laptop stand" |
| **Both** | ✅ Handles entire conversation flow perfectly | Full stateful conversation |

**Winner:** Session + Context 🏆🏆🏆

## 💰 Token Cost Analysis

### Example: E-commerce Support (5 turns)

**Setup:**
- User has 10 orders in database
- Each order: ~200 tokens
- Conversation: 5 turns × 200 tokens = 1000 tokens

#### Without Context (everything in prompts)
```
Turn 1: 1000 (conversation) + 2000 (all orders) = 3000 tokens
Turn 2: 1400 (conversation) + 2000 (all orders) = 3400 tokens
Turn 3: 1800 (conversation) + 2000 (all orders) = 3800 tokens
Turn 4: 2200 (conversation) + 2000 (all orders) = 4200 tokens
Turn 5: 2600 (conversation) + 2000 (all orders) = 4600 tokens
───────────────────────────────────────────────────────
Total: 19,000 tokens
Cost (GPT-4): ~$0.57 USD
```

#### With Context (fetch on demand)
```
Turn 1: 1000 (conversation) + 200 (1 order fetched) = 1200 tokens
Turn 2: 1400 (conversation) + 200 (1 order fetched) = 1600 tokens
Turn 3: 1800 (conversation) + 0 (no fetch) = 1800 tokens
Turn 4: 2200 (conversation) + 0 (no fetch) = 2200 tokens
Turn 5: 2600 (conversation) + 0 (no fetch) = 2600 tokens
───────────────────────────────────────────────────────
Total: 9,400 tokens
Cost (GPT-4): ~$0.28 USD
```

**Savings: 50% 💰**

## 🏗️ Architecture Patterns

### Pattern 1: Session Only (Chatbot)
```
User ──► Session ──► Agent ──► LLM ──► Response
         (history)        (+ history)
```

**Good for:**
- Simple chatbots
- No user-specific data needed
- Conversational AI assistants

**Limitations:**
- Can't access external data
- No business logic
- Everything must be in prompts

---

### Pattern 2: Context Only (API Assistant)
```
User ──► Agent ──► LLM ──► Tools ──► Context ──► Response
                          (fetch)   (data)
```

**Good for:**
- Single-turn requests
- API/tool-heavy applications
- When conversation history not important

**Limitations:**
- No conversation memory
- User must repeat context
- Poor multi-turn UX

---

### Pattern 3: Session + Context (Production)
```
          ┌─► Session ──► History ──┐
          │   (memory)              │
User ─────┤                         ├──► Agent ──► LLM ──► Tools ──► Context ──► Response
          │                         │            (decide)           (data/logic)
          └─► Context ──► Data ─────┘
              (state)
```

**Good for:**
- Production applications
- E-commerce, support, booking systems
- Any app with user accounts
- Complex multi-turn workflows

**Advantages:**
- Full conversation flow
- Access to user data
- Business logic enforcement
- Cost-efficient
- Scalable

## 🎯 Decision Tree: Which Approach?

```
Do you need multi-turn conversations?
│
├─► NO ──► Do you need user-specific data or business logic?
│          │
│          ├─► NO ──► Simple Agent (no session, no context)
│          └─► YES ──► Context Only
│
└─► YES ──► Do you need user-specific data or business logic?
           │
           ├─► NO ──► Session Only
           └─► YES ──► Session + Context ⭐ (RECOMMENDED)
```

## 📝 Code Comparison

### Example: "Apply my usual discount"

#### Session Only ❌
```python
# Agent has no idea what "usual discount" means
# No access to user tier or discount history
result = await Runner.run(
    agent,
    "Apply my usual discount",
    session=session  # Only has conversation history
)
# Result: Agent asks clarifying questions or fails
```

#### Context Only ❌
```python
# Agent doesn't remember any previous conversation
# Can access discount history but loses context
result = await Runner.run(
    agent,
    "Apply my usual discount",
    context=context  # Has user data but no memory
)
# Result: Works first time, but forgets if user asks follow-up
```

#### Session + Context ✅
```python
# Agent remembers conversation AND has access to user data
result = await Runner.run(
    agent,
    "Apply my usual discount",
    session=session,  # Knows what conversation led here
    context=context   # Knows "usual discount" = 20% for silver tier
)
# Result: "Applied 20% discount for your silver tier membership!"
```

## 🧪 Test Scenarios

### Test 1: Memory
```
Turn 1: "What's my order status?"
Turn 2: "When will it arrive?"  ← References "it" from Turn 1
```

| Session Only | Context Only | Both |
|--------------|--------------|------|
| ✅ Knows "it" | ❌ Lost context | ✅ Knows "it" |
| ❌ No order data | ✅ Has order data | ✅ Has order data |
| ❌ FAILS | ❌ FAILS | ✅ SUCCESS |

---

### Test 2: Business Logic
```
User tier: Bronze (max 10% discount)
Request: "Give me a 50% discount"
```

| Session Only | Context Only | Both |
|--------------|--------------|------|
| ❌ No tier info | ✅ Has tier info | ✅ Has tier info |
| ❌ Can't enforce | ✅ Enforces limit | ✅ Enforces limit |
| ❌ FAILS | ✅ SUCCESS | ✅ SUCCESS |

---

### Test 3: Personalization
```
Turn 1: "I prefer email notifications"
Turn 2: "Actually, change it to SMS"
Turn 3: "What are my notification settings?"
```

| Session Only | Context Only | Both |
|--------------|--------------|------|
| ✅ Remembers conversation | ⚠️ Forgets after each turn | ✅ Remembers conversation |
| ❌ Can't persist changes | ✅ Can persist changes | ✅ Can persist changes |
| ❌ FAILS | ⚠️ PARTIAL | ✅ SUCCESS |

## 🎓 Key Learnings

### 1. Session = Conversation Flow
Think of Session as the conversation transcript that both the user and agent refer back to.

**Without Session:**
```
User: "What's the weather in Paris?"
Agent: "It's 15°C"
User: "What about tomorrow?"
Agent: "Tomorrow in... where?" ❌
```

**With Session:**
```
User: "What's the weather in Paris?"
Agent: "It's 15°C"
User: "What about tomorrow?"
Agent: "Tomorrow in Paris will be 17°C" ✅
```

### 2. Context = Application Intelligence
Think of Context as the agent's "backend" - database access, user info, business rules.

**Without Context:**
```
Tool: check_order_status(order_id)
Agent: ❌ Can't fetch orders - no database connection
```

**With Context:**
```
Tool: check_order_status(order_id)
       ↓
     Context.order_history[order_id]
       ↓
Agent: ✅ "Your order is being shipped!"
```

### 3. Together = Production Ready
Session provides UX, Context provides functionality.

**Real-world equation:**
```
Conversational UX (Session)
+
Business Logic (Context)
=
Production-Ready Agent 🚀
```

## 🎁 Bonus: Migration Path

If you already have an agent, here's how to upgrade:

### Stage 1: No Session, No Context
```python
result = await Runner.run(agent, "Hello")
```
✅ Works for simple one-off queries
❌ No memory, no state

### Stage 2: Add Session
```python
session = RedisSession.from_url("user_123")
result = await Runner.run(agent, "Hello", session=session)
```
✅ Conversation memory
❌ Still no user data or business logic

### Stage 3: Add Context
```python
session = RedisSession.from_url("user_123")
context = UserContext(user_id="123", tier="gold", ...)
result = await Runner.run(agent, "Hello", session=session, context=context)
```
✅ Conversation memory
✅ User data & business logic
✅ Production ready! 🎉

## 🏁 Conclusion

| Use Case | Recommended Approach | Why? |
|----------|---------------------|------|
| Simple Q&A | Neither | Overkill |
| Chatbot | Session Only | Need conversation flow |
| API Tool | Context Only | Need data access |
| **Production App** | **Session + Context** | **Need everything** ⭐ |

**The Bottom Line:**

- **Session** fills the gap of "What did we talk about?"
- **Context** fills the gap of "Who is this user and what can I do?"
- **Together** they fill ALL the gaps for a production-ready conversational agent! 🚀

---

**Try the example:** `python script.py` to see it in action!
