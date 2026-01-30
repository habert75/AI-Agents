# Context with Dependencies (Logger, Data Fetchers, DB Clients)
# Documentation: https://openai.github.io/openai-agents-python/context/

import asyncio
import logging
from dataclasses import dataclass
from typing import Dict, List
from agents import Agent, RunContextWrapper, Runner, function_tool
from dotenv import load_dotenv

load_dotenv()


# Custom logger setup
class AgentLogger:
    """Custom logger for agent operations."""

    def __init__(self, name: str):
        self.logger = logging.getLogger(name)
        self.logger.setLevel(logging.INFO)

        # Console handler
        handler = logging.StreamHandler()
        handler.setLevel(logging.INFO)
        formatter = logging.Formatter(
            "%(asctime)s - %(name)s - %(levelname)s - %(message)s", datefmt="%H:%M:%S"
        )
        handler.setFormatter(formatter)
        self.logger.addHandler(handler)

    def info(self, message: str):
        self.logger.info(message)

    def warning(self, message: str):
        self.logger.warning(message)

    def error(self, message: str):
        self.logger.error(message)


# Mock data fetcher (could be a DB client, API client, etc.)
class DataFetcher:
    """Mock data fetcher - in production, this could be a database client."""

    def __init__(self):
        self._cache: Dict[str, any] = {
            "users": [
                {"id": 1, "name": "Alice", "email": "alice@example.com"},
                {"id": 2, "name": "Bob", "email": "bob@example.com"},
                {"id": 3, "name": "Carol", "email": "carol@example.com"},
            ],
            "products": [
                {"id": 101, "name": "Laptop", "price": 999.99},
                {"id": 102, "name": "Mouse", "price": 29.99},
                {"id": 103, "name": "Keyboard", "price": 79.99},
            ],
        }

    async def fetch_users(self) -> List[Dict]:
        """Simulate async database query."""
        await asyncio.sleep(0.1)  # Simulate network delay
        return self._cache["users"]

    async def fetch_products(self) -> List[Dict]:
        """Simulate async database query."""
        await asyncio.sleep(0.1)  # Simulate network delay
        return self._cache["products"]

    async def fetch_user_by_id(self, user_id: int) -> Dict:
        """Fetch a specific user."""
        await asyncio.sleep(0.05)
        users = await self.fetch_users()
        for user in users:
            if user["id"] == user_id:
                return user
        return {}


# Context with dependencies
@dataclass
class AppContext:
    """Application context containing dependencies.

    This pattern is useful for:
    - Dependency injection
    - Sharing DB connections, API clients
    - Centralized logging
    - Configuration management
    """

    logger: AgentLogger
    data_fetcher: DataFetcher
    user_id: int


# Tools using dependencies from context
@function_tool
async def list_users(wrapper: RunContextWrapper[AppContext]) -> str:
    """List all users in the system."""
    ctx = wrapper.context

    ctx.logger.info(f"User {ctx.user_id} requested user list")

    users = await ctx.data_fetcher.fetch_users()
    user_list = "\n".join([f"- {u['name']} ({u['email']})" for u in users])

    ctx.logger.info(f"Returned {len(users)} users")
    return f"Users in system:\n{user_list}"


@function_tool
async def list_products(wrapper: RunContextWrapper[AppContext]) -> str:
    """List all products in the catalog."""
    ctx = wrapper.context

    ctx.logger.info(f"User {ctx.user_id} requested product list")

    products = await ctx.data_fetcher.fetch_products()
    product_list = "\n".join([f"- {p['name']}: ${p['price']}" for p in products])

    ctx.logger.info(f"Returned {len(products)} products")
    return f"Products:\n{product_list}"


@function_tool
async def get_user_info(wrapper: RunContextWrapper[AppContext], user_id: int) -> str:
    """Get information about a specific user."""
    ctx = wrapper.context

    ctx.logger.info(f"User {ctx.user_id} requested info for user {user_id}")

    try:
        user = await ctx.data_fetcher.fetch_user_by_id(user_id)
        if user:
            ctx.logger.info(f"Found user: {user['name']}")
            return f"User #{user['id']}: {user['name']} - {user['email']}"
        else:
            ctx.logger.warning(f"User {user_id} not found")
            return f"User with ID {user_id} not found"
    except Exception as e:
        ctx.logger.error(f"Error fetching user {user_id}: {str(e)}")
        return f"Error fetching user information"


@function_tool
async def log_action(wrapper: RunContextWrapper[AppContext], action: str) -> str:
    """Log a custom action."""
    ctx = wrapper.context
    ctx.logger.info(f"User {ctx.user_id} performed action: {action}")
    return f"Action logged: {action}"


async def main():
    print("=== Context with Dependencies ===\n")

    # Create dependencies
    logger = AgentLogger("AgentApp")
    data_fetcher = DataFetcher()

    # Create context with dependencies
    app_context = AppContext(logger=logger, data_fetcher=data_fetcher, user_id=1)

    # Create agent
    agent = Agent[AppContext](
        name="Data Assistant",
        instructions="""You are a helpful assistant that can access user and product data.
        You have access to a logger and database through your tools.
        Always log important actions.""",
        tools=[list_users, list_products, get_user_info, log_action],
    )

    print("Example 1: List users (observe logs)\n")
    result1 = await Runner.run(
        starting_agent=agent,
        input="Show me all users in the system",
        context=app_context,
    )
    print(f"\nResult: {result1.final_output}\n")
    print("-" * 60)

    print("\nExample 2: Get specific user info\n")
    result2 = await Runner.run(
        starting_agent=agent,
        input="Get information about user with ID 2",
        context=app_context,
    )
    print(f"\nResult: {result2.final_output}\n")
    print("-" * 60)

    print("\nExample 3: List products\n")
    result3 = await Runner.run(
        starting_agent=agent,
        input="What products are available?",
        context=app_context,
    )
    print(f"\nResult: {result3.final_output}\n")
    print("-" * 60)

    print("\nExample 4: Complex query using multiple tools\n")
    result4 = await Runner.run(
        starting_agent=agent,
        input="List all users and then get details for user 3, and log that I'm reviewing the data",
        context=app_context,
    )
    print(f"\nResult: {result4.final_output}\n")

    print("\n=== Context with Dependencies Benefits ===")
    print("✓ Dependency injection pattern")
    print("✓ Share DB connections across tools")
    print("✓ Centralized logging and monitoring")
    print("✓ API clients and external service connections")
    print("✓ Configuration management")
    print("✓ Helper functions and utilities")
    print("✓ Clean separation of concerns")
    print("✓ Easy testing (mock dependencies)")


if __name__ == "__main__":
    asyncio.run(main())
