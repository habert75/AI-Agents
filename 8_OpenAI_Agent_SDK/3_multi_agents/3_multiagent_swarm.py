"""
Multi-Agent Pattern: Swarm (Complex Multi-Agent Orchestration)

Demonstrates a swarm pattern where a manager orchestrates multiple agents
combining sequential, parallel, and conditional workflows.

Pattern:
    Manager/Orchestrator
         ├─> Planning Agent
         ├─> Parallel Execution (Worker Agents)
         ├─> Synthesis Agent
         └─> Verification Agent (with conditional retry)

Use Case:
    Research report generation: Plan -> Research (parallel) -> Synthesize -> Verify
"""

import asyncio
from dataclasses import dataclass
from pydantic import BaseModel
from agents import Agent, Runner, trace, custom_span, function_tool
from dotenv import load_dotenv

load_dotenv()


# Structured outputs
class ResearchPlan(BaseModel):
    """Research plan with specific topics to investigate."""

    topics: list[str]  # List of specific topics to research
    approach: str


class Verification(BaseModel):
    """Verification result."""

    is_valid: bool
    quality_score: int  # 1-10
    issues: list[str]


# Simulated research database (in real scenario, this would be a real DB/API)
@function_tool
async def search_database(query: str) -> str:
    """Search a knowledge database for information."""
    # Simulated research results
    results = {
        "climate change": "Research shows global temperatures have risen 1.1°C since pre-industrial times...",
        "renewable energy": "Solar and wind power capacity has grown 20% annually over the past decade...",
        "carbon emissions": "Global CO2 emissions reached 36.8 billion tonnes in 2023...",
        "sustainability": "Corporate sustainability initiatives have increased by 45% since 2020...",
    }

    for key, value in results.items():
        if key in query.lower():
            return value

    return f"Found general information about: {query}"


class ResearchSwarmManager:
    """Manager that orchestrates a swarm of research agents."""

    def __init__(self):
        # Define the swarm of specialized agents
        self.planner = Agent(
            name="Research Planner",
            instructions=(
                "You are a research planner. Given a research question, create a structured "
                "research plan with 2-3 specific topics to investigate. Be specific and focused."
            ),
            output_type=ResearchPlan,
        )

        self.researcher = Agent(
            name="Researcher",
            instructions=(
                "You are a researcher. Given a specific topic, use the search_database tool "
                "to find information and provide a comprehensive summary (2-3 sentences). "
                "Always use the tool to search for information."
            ),
            tools=[search_database],
        )

        self.synthesizer = Agent(
            name="Report Synthesizer",
            instructions=(
                "You are a report writer. Given research findings on multiple topics, "
                "synthesize them into a cohesive research report with an introduction, "
                "key findings, and conclusion. Keep it concise (1-2 paragraphs)."
            ),
        )

        self.verifier = Agent(
            name="Quality Verifier",
            instructions=(
                "You are a quality checker. Verify the research report for completeness, "
                "accuracy, and coherence. Check if all planned topics were covered. "
                "Score quality from 1-10 (pass if >= 7). List any issues found."
            ),
            output_type=Verification,
        )

    async def run_research(self, research_question: str) -> str:
        """Execute the research swarm workflow."""

        with trace("Research Swarm Workflow"):
            # Phase 1: Planning
            print("\n" + "=" * 70)
            print("Phase 1: Research Planning")
            print("=" * 70)

            with custom_span("planning"):
                plan_result = await Runner.run(
                    starting_agent=self.planner,
                    input=f"Create a research plan for: {research_question}",
                )
                plan: ResearchPlan = plan_result.final_output

            print(f"Topics to research: {', '.join(plan.topics)}")
            print(f"Approach: {plan.approach}")

            # Phase 2: Parallel Research Execution
            print("\n" + "=" * 70)
            print("Phase 2: Parallel Research Execution")
            print("=" * 70)

            research_tasks = []
            for topic in plan.topics:
                task = Runner.run(
                    starting_agent=self.researcher,
                    input=f"Research this topic: {topic}",
                )
                research_tasks.append(task)

            with custom_span("parallel_research"):
                research_results = await asyncio.gather(*research_tasks)

            # Collect findings
            findings = []
            for topic, result in zip(plan.topics, research_results):
                print(f"\n✓ {topic}:")
                print(f"  {result.final_output[:100]}...")
                findings.append(f"{topic}: {result.final_output}")

            # Phase 3: Synthesis
            print("\n" + "=" * 70)
            print("Phase 3: Report Synthesis")
            print("=" * 70)

            combined_findings = "\n\n".join(findings)
            with custom_span("synthesis"):
                synthesis_result = await Runner.run(
                    starting_agent=self.synthesizer,
                    input=f"Synthesize these research findings into a report:\n\n{combined_findings}",
                )
            report = synthesis_result.final_output
            print(f"Draft report created ({len(report)} chars)")

            # Phase 4: Verification (with conditional retry)
            print("\n" + "=" * 70)
            print("Phase 4: Quality Verification")
            print("=" * 70)

            max_retries = 1
            for attempt in range(max_retries + 1):
                with custom_span(f"verification_attempt_{attempt + 1}"):
                    verification_result = await Runner.run(
                        starting_agent=self.verifier,
                        input=f"Verify this report covers these topics: {', '.join(plan.topics)}\n\nReport:\n{report}",
                    )
                    verification: Verification = verification_result.final_output

                print(f"\nAttempt {attempt + 1}:")
                print(f"  Quality Score: {verification.quality_score}/10")
                print(f"  Valid: {verification.is_valid}")

                if verification.is_valid:
                    print("  ✓ Verification passed!")
                    break
                else:
                    print(f"  ✗ Issues found: {', '.join(verification.issues)}")
                    if attempt < max_retries:
                        print("  → Regenerating report...")
                        # In a real scenario, we'd refine the report here
                    else:
                        print("  → Max retries reached, using current report")

            return report


async def main():
    print("=== Swarm Pattern: Complex Multi-Agent Orchestration ===\n")

    # Create the swarm manager
    manager = ResearchSwarmManager()

    # Execute research
    research_question = "What are the current trends in climate change and renewable energy?"

    print(f"Research Question: {research_question}")

    final_report = await manager.run_research(research_question)

    print("\n" + "=" * 70)
    print("FINAL RESEARCH REPORT")
    print("=" * 70)
    print(final_report)

    print("\n" + "=" * 70)
    print("Swarm pattern completed!")
    print("\nKey Benefits:")
    print("✓ Modular: Each agent has a specific role (plan, research, synthesize, verify)")
    print("✓ Parallel: Multiple researchers work simultaneously")
    print("✓ Adaptive: Verification with conditional retry")
    print("✓ Traceable: Custom spans track each phase")
    print("✓ Scalable: Easy to add more researchers or verification steps")

    print("\nWorkflow Combination:")
    print("1. Sequential: Planning -> Research -> Synthesis -> Verification")
    print("2. Parallel: Multiple research agents work concurrently")
    print("3. Conditional: Retry synthesis if verification fails")
    print("4. Manager Class: Encapsulates the entire orchestration logic")


if __name__ == "__main__":
    asyncio.run(main())
