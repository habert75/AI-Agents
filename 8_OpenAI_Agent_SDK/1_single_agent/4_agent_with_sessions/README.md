# Agent with Redis Sessions

This project demonstrates Redis-backed session memory for maintaining persistent conversation history across multiple agent runs.

Documentation: https://openai.github.io/openai-agents-python/sessions/

---

## Features Demonstrated

✓ **Persistent conversation history** with Redis
✓ **Session isolation** - multiple independent conversations
✓ **TTL (Time-To-Live)** - automatic message expiration
✓ **Multi-tenancy** - custom key prefixes for isolation
✓ **Scalable** - Redis handles distributed sessions
✓ **Session management** - get, clear, and query items

---

## Prerequisites

1. **Docker** (for running Redis)
2. **Python 3.12+**
3. **uv** package manager

---

## Quick Start

### 1. Start Redis Server

```bash
# Start Redis in the background
docker-compose up -d

# Check Redis is running
docker-compose ps

# View Redis logs
docker-compose logs -f redis
```

### 2. Install Dependencies

```bash
# Activate virtual environment
source .venv/bin/activate

# Install dependencies (if not already done)
uv sync
```

### 3. Run the Example

```bash
python script.py
```

---

## What the Example Demonstrates

### Main Demo (`main()`)

1. **Session Creation**
   - Creates a Redis session with ID `redis_conversation_123`
   - Tests connectivity with `ping()`
   - Clears previous session data for clean start

2. **Multi-Turn Conversation**
   ```
   Turn 1: "What city is the Golden Gate Bridge in?"
   Turn 2: "What state is it in?"  (remembers San Francisco)
   Turn 3: "What's the population of that state?"  (remembers California)
   ```
   The agent remembers context across turns!

3. **Session Persistence**
   - Shows total messages stored in Redis
   - Demonstrates querying latest items with `get_items(limit=2)`

4. **Session Isolation**
   - Creates second session with different ID
   - Proves sessions don't interfere with each other
   - Each session maintains independent history

5. **TTL (Time-To-Live)**
   - Creates session with 1-hour expiration
   - Messages automatically expire after TTL
   - Useful for temporary conversations

### Advanced Demo (`demonstrate_advanced_features()`)

- **Multi-Tenancy with Custom Key Prefixes**
  - Uses `key_prefix="tenant_abc:sessions"`
  - Enables session isolation per tenant/organization
  - Perfect for SaaS applications

---

## Redis Session API

### Creating a Session

```python
from agents.extensions.memory import RedisSession

# Basic session
session = RedisSession.from_url(
    "session_id_123",
    url="redis://localhost:6379/0"
)

# With TTL (messages expire after 1 hour)
session = RedisSession.from_url(
    "session_id_456",
    url="redis://localhost:6379/0",
    ttl=3600
)

# With custom key prefix (multi-tenancy)
session = RedisSession.from_url(
    "user_789",
    url="redis://localhost:6379/0",
    key_prefix="tenant_xyz:sessions"
)
```

### Using Sessions

```python
from agents import Agent, Runner

agent = Agent(
    name="Assistant",
    instructions="You are helpful."
)

# First message
result1 = await Runner.run(
    agent,
    "My name is Alice",
    session=session
)

# Subsequent messages (agent remembers)
result2 = await Runner.run(
    agent,
    "What's my name?",
    session=session
)
```

### Session Management

```python
# Check connectivity
is_connected = await session.ping()

# Get all messages
all_items = await session.get_items()

# Get latest N messages
latest = await session.get_items(limit=5)

# Clear session
await session.clear_session()

# Close connection
await session.close()
```

---

## Docker Commands

### Start Redis
```bash
docker-compose up -d
```

### Stop Redis
```bash
docker-compose down
```

### Stop and Remove Data
```bash
docker-compose down -v
```

### View Logs
```bash
docker-compose logs -f redis
```

### Connect to Redis CLI
```bash
docker exec -it agent-redis redis-cli
```

### Inspect Data in Redis
```bash
# Connect to Redis
docker exec -it agent-redis redis-cli

# List all keys
KEYS *

# Get a specific session
KEYS *redis_conversation_123*

# View session data
GET sessions:redis_conversation_123

# View all session keys with prefix
KEYS tenant_abc:sessions:*
```

---

## Redis Configuration

### Dockerfile
- Based on `redis:7.4-alpine`
- Enables append-only file (AOF) persistence
- Health checks every 5 seconds
- Exposes port 6379

### docker-compose.yml
- Named container: `agent-redis`
- Volume for data persistence: `redis-data`
- Network: `agent-network`
- Restart policy: `unless-stopped`

---

## Use Cases

### 1. Chatbot with Memory
Maintain conversation context across multiple interactions:
```python
# User can leave and come back, conversation continues
session = RedisSession.from_url(user_id, ...)
```

### 2. Multi-User Applications
Isolate sessions per user:
```python
session = RedisSession.from_url(
    f"user_{user_id}",
    url="redis://localhost:6379/0"
)
```

### 3. Multi-Tenant SaaS
Isolate data per organization:
```python
session = RedisSession.from_url(
    session_id,
    key_prefix=f"tenant_{org_id}:sessions"
)
```

### 4. Temporary Conversations
Auto-expire sessions after inactivity:
```python
session = RedisSession.from_url(
    session_id,
    ttl=1800  # 30 minutes
)
```

### 5. Distributed Systems
Redis enables session sharing across multiple servers:
```python
# Multiple app instances can access same session
session = RedisSession.from_url(
    session_id,
    url="redis://shared-redis:6379/0"
)
```

---

## Architecture

```
┌─────────────┐
│   Python    │
│   Agent     │
└──────┬──────┘
       │
       │ RedisSession
       │
       ▼
┌─────────────┐
│    Redis    │
│  (Docker)   │
│  Port 6379  │
└─────────────┘
       │
       │ Persistent
       │ Storage
       ▼
┌─────────────┐
│   Volume    │
│ redis-data  │
└─────────────┘
```

---

## Benefits of Redis Sessions

### Persistence
- **Survives restarts**: Conversation history persists after app restart
- **Durable storage**: Redis AOF ensures data durability
- **Long-term memory**: Sessions can last indefinitely

### Scalability
- **Distributed**: Multiple app instances share sessions
- **High performance**: Redis handles thousands of requests/second
- **Concurrent access**: Thread-safe session management

### Flexibility
- **TTL support**: Automatic cleanup of old sessions
- **Custom prefixes**: Multi-tenancy isolation
- **Query capability**: Access conversation history
- **Partial retrieval**: Get latest N messages

### Production-Ready
- **Battle-tested**: Redis is widely used in production
- **Monitoring**: Built-in health checks
- **High availability**: Redis Sentinel/Cluster support
- **Backup/restore**: Standard Redis backup tools work

---

## Comparison with Other Session Backends

| Feature | In-Memory | SQLite | Redis |
|---------|-----------|--------|-------|
| Persistence | ❌ | ✅ | ✅ |
| Distributed | ❌ | ❌ | ✅ |
| Performance | ⚡⚡⚡ | ⚡⚡ | ⚡⚡⚡ |
| Scalability | ❌ | ❌ | ✅ |
| TTL Support | ❌ | Manual | ✅ |
| Production | ❌ | Small apps | Large apps |

---

## Troubleshooting

### Redis Not Running
```bash
Error: Redis server is not available!

Solution:
docker-compose up -d
```

### Connection Refused
```bash
Error: Connection refused

Check:
1. Redis is running: docker-compose ps
2. Port 6379 is available: netstat -an | grep 6379
3. Docker network is correct
```

### Permission Denied
```bash
Error: Permission denied

Solution:
sudo chown -R $USER:$USER redis-data/
```

### Data Not Persisting
```bash
Check volume:
docker volume inspect 4_agent_with_sessions_redis-data

Verify AOF is enabled:
docker exec -it agent-redis redis-cli CONFIG GET appendonly
```

---

## Advanced Topics

### Custom Redis Configuration

Create `redis.conf`:
```conf
# Memory
maxmemory 256mb
maxmemory-policy allkeys-lru

# Persistence
save 900 1
save 300 10
save 60 10000

appendonly yes
appendfsync everysec
```

Update `docker-compose.yml`:
```yaml
services:
  redis:
    volumes:
      - ./redis.conf:/usr/local/etc/redis/redis.conf
    command: redis-server /usr/local/etc/redis/redis.conf
```

### Redis Cluster for High Availability

For production, consider Redis Cluster or Sentinel for high availability and automatic failover.

### Monitoring

Use Redis monitoring tools:
- `redis-cli INFO`
- RedisInsight (GUI)
- Prometheus + Redis Exporter

---

## Additional Resources

- [OpenAI Agents SDK Sessions](https://openai.github.io/openai-agents-python/sessions/)
- [Redis Documentation](https://redis.io/documentation)
- [Redis Python Client](https://redis-py.readthedocs.io/)
- [Docker Compose Reference](https://docs.docker.com/compose/)

---

## Example Output

```
=== Redis Session Example ===
This example requires Redis to be running on localhost:6379
Start Redis with: docker-compose up -d

✓ Connected to Redis successfully!
Session ID: redis_conversation_123
✓ Session cleared for clean demonstration.
The agent will remember previous messages automatically.

============================================================
First turn:
User: What city is the Golden Gate Bridge in?
Assistant: San Francisco

============================================================
Second turn:
User: What state is it in?
Assistant: California

============================================================
Third turn:
User: What's the population of that state?
Assistant: Approximately 39 million people

============================================================
=== Conversation Complete ===
Notice how the agent remembered the context from previous turns!
Redis session automatically handles conversation history with persistence.

=== Session Persistence Demo ===
Total messages stored in Redis: 6

=== Latest Items Demo ===
Latest 2 items:
  1. user: What's the population of that state?
  2. assistant: Approximately 39 million people

=== Session Isolation Demo ===
Creating a new session with different ID...
New session response: Hello! How can I help you?
✓ Original session has 6 items
✓ New session has 2 items
✓ Sessions are completely isolated!

=== TTL Demo ===
✓ Created session with 1-hour TTL - messages will auto-expire

✓ All sessions closed successfully

============================================================
=== Advanced Features Demo ===
Custom key prefix demo:
✓ Session with custom key prefix created successfully
✓ This enables multi-tenancy with session isolation
✓ Tenant session has 2 items stored with custom prefix
```
