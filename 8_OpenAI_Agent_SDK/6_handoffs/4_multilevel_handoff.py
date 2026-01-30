"""
Multi-Level Handoff Example

Demonstrates hierarchical handoffs where agents can hand off to other agents,
which can themselves hand off to even more specialized agents.

Pattern:
    L1: Triage Agent
         ├─> L2: Technical Agent
         │        ├─> L3: Network Specialist
         │        └─> L3: Database Specialist
         └─> L2: Business Agent
                  ├─> L3: Sales Specialist
                  └─> L3: Marketing Specialist

Use Case:
    Complex organizational support system with multiple tiers of specialization.
    First tier routes by department, second tier routes by sub-specialty.

Documentation: https://openai.github.io/openai-agents-python/ref/handoffs/
"""

import asyncio
from agents import Agent, Runner, function_tool, trace
from dotenv import load_dotenv

load_dotenv()


# Level 3 Specialist Tools
@function_tool
def diagnose_network(issue_description: str) -> str:
    """Diagnose network connectivity issues.

    Args:
        issue_description: Description of the network issue

    Returns:
        Diagnostic result
    """
    return f"Network diagnostic for '{issue_description}': Packet loss detected on router R-247. Recommendation: Reset router and check cables."


@function_tool
def diagnose_database(query: str) -> str:
    """Diagnose database performance issues.

    Args:
        query: Description of the database issue

    Returns:
        Diagnostic result
    """
    return f"Database diagnostic for '{query}': Slow query detected. Missing index on user_id column. Recommendation: Add composite index (user_id, created_at)."


@function_tool
def get_sales_metrics(product: str) -> str:
    """Get sales performance metrics.

    Args:
        product: Product name

    Returns:
        Sales metrics
    """
    return f"Sales metrics for {product}: 1,234 units sold this month (+15% MoM). Revenue: $56,789. Top region: Northeast."


@function_tool
def get_marketing_analytics(campaign: str) -> str:
    """Get marketing campaign analytics.

    Args:
        campaign: Campaign name

    Returns:
        Marketing analytics
    """
    return f"Campaign '{campaign}' analytics: 45,000 impressions, 1,234 clicks (2.7% CTR), 89 conversions (7.2% conversion rate). ROI: 245%."


async def main():
    print("=== Multi-Level Handoff Pattern ===\n")

    # LEVEL 3: Deep specialists
    network_specialist = Agent(
        name="Network Specialist",
        instructions=(
            "You are a network infrastructure specialist. Diagnose and resolve "
            "network connectivity, routing, and firewall issues. Use your diagnostic tools."
        ),
        tools=[diagnose_network],
    )

    database_specialist = Agent(
        name="Database Specialist",
        instructions=(
            "You are a database performance specialist. Diagnose and resolve "
            "database queries, indexing, and optimization issues. Use your diagnostic tools."
        ),
        tools=[diagnose_database],
    )

    sales_specialist = Agent(
        name="Sales Specialist",
        instructions=(
            "You are a sales analyst. Provide sales metrics, revenue analysis, "
            "and sales performance insights. Use your metrics tools."
        ),
        tools=[get_sales_metrics],
    )

    marketing_specialist = Agent(
        name="Marketing Specialist",
        instructions=(
            "You are a marketing analyst. Provide campaign analytics, ROI analysis, "
            "and marketing performance insights. Use your analytics tools."
        ),
        tools=[get_marketing_analytics],
    )

    # LEVEL 2: Department specialists with handoffs to Level 3
    technical_agent = Agent(
        name="Technical Department Agent",
        instructions=(
            "You are a technical department coordinator. You handle technical issues "
            "and can escalate to specialized teams:\n"
            "- Network issues -> Network Specialist\n"
            "- Database issues -> Database Specialist\n"
            "Assess the issue and handoff to the appropriate specialist if needed."
        ),
        handoffs=[network_specialist, database_specialist],
    )

    business_agent = Agent(
        name="Business Department Agent",
        instructions=(
            "You are a business department coordinator. You handle business inquiries "
            "and can escalate to specialized teams:\n"
            "- Sales questions -> Sales Specialist\n"
            "- Marketing questions -> Marketing Specialist\n"
            "Assess the request and handoff to the appropriate specialist if needed."
        ),
        handoffs=[sales_specialist, marketing_specialist],
    )

    # LEVEL 1: Top-level triage with handoffs to Level 2
    triage_agent = Agent(
        name="L1 Triage Agent",
        instructions=(
            "You are the first point of contact. Route requests to departments:\n"
            "- Technical issues (network, database, systems) -> Technical Department\n"
            "- Business questions (sales, marketing, analytics) -> Business Department\n"
            "Analyze the request and route to the correct department."
        ),
        handoffs=[technical_agent, business_agent],
    )

    # Test cases demonstrating multi-level routing
    test_cases = [
        {
            "title": "Network Issue (L1 -> L2 Tech -> L3 Network)",
            "input": "Our office network is extremely slow and users can't connect to shared drives. Can you help diagnose this?",
        },
        {
            "title": "Database Issue (L1 -> L2 Tech -> L3 Database)",
            "input": "Our user dashboard is loading very slowly. The database queries seem to be taking forever. What's wrong?",
        },
        {
            "title": "Sales Analytics (L1 -> L2 Business -> L3 Sales)",
            "input": "I need to see how our flagship product is performing this month. Can you pull the sales numbers?",
        },
        {
            "title": "Marketing Analytics (L1 -> L2 Business -> L3 Marketing)",
            "input": "How is our summer promotion campaign performing? I need the key metrics and ROI.",
        },
    ]

    for i, test_case in enumerate(test_cases, 1):
        print(f"\n{'=' * 70}")
        print(f"Test Case {i}: {test_case['title']}")
        print(f"{'=' * 70}")
        print(f"Request: {test_case['input']}\n")
        print("-" * 70)

        with trace(f"Multi-Level Handoff - Case {i}"):
            result = await Runner.run(
                starting_agent=triage_agent,
                input=test_case['input']
            )

            print("\nResult:")
            print(result.final_output)
            print("\n[Handoff Chain Executed Successfully]")

    print("\n" + "=" * 70)
    print("Multi-Level Handoff Pattern Completed!")
    print("\nKey Concepts:")
    print("✓ Hierarchical Routing: Multiple levels of specialization")
    print("✓ Progressive Delegation: L1 -> L2 -> L3 as needed")
    print("✓ Domain Separation: Each level handles appropriate scope")
    print("✓ Flexible Architecture: Easy to add new specialists at any level")

    print("\nHandoff Flow:")
    print("1. User contacts L1 Triage Agent")
    print("2. L1 routes to L2 Department Agent (Technical or Business)")
    print("3. L2 assesses and routes to L3 Specialist (Network, DB, Sales, Marketing)")
    print("4. L3 Specialist uses tools and provides expert solution")
    print("5. Result flows back through the chain to user")

    print("\nBenefits:")
    print("✓ Clear Separation of Concerns: Each tier has specific responsibility")
    print("✓ Scalability: Easy to add new departments and specialists")
    print("✓ Expertise Focus: Specialists only handle their domain")
    print("✓ Maintainability: Changes to one specialist don't affect others")

    print("\nReal-World Applications:")
    print("- Enterprise IT support systems")
    print("- Hospital patient routing (ER -> Department -> Specialist)")
    print("- Government service routing (County -> Department -> Officer)")
    print("- University support (General -> School -> Department -> Professor)")


if __name__ == "__main__":
    asyncio.run(main())
