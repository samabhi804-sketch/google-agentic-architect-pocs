"""Multi-agent coordinator POC: one front door, two specialists.

Exam domain: Developing custom agents (~33%).
Concepts demonstrated:
- Coordinator + sub_agents: the coordinator LLM delegates by transferring
  control to a specialist, chosen from each sub-agent's description
- The two specialists are POC 03 (RAG over standards docs) and POC 01
  (catalog/pipeline/cost tools), vendored so this POC is self-contained
- AgentTool alternative: wrap a specialist as a tool instead of
  transferring (build_agent_tool_coordinator below) — coordinator keeps
  control and can combine answers from both specialists in one turn
- Deterministic routing mirror (routing.py): keyword classification that
  is unit-testable without a model and doubles as evalset labels

Run it (needs a Gemini API key or Google Cloud project):
    pip install -r requirements.txt
    export GOOGLE_API_KEY=...
    adk run .   /   adk web

Try asking:
    "What is the freshness SLA for claims data?"      -> standards (RAG)
    "Is the agent_commission pipeline within SLA?"    -> catalog (tools)
    "Who approves an agent writing to production?"    -> standards (RAG)
    "Write me a poem about monsoon in Pune"           -> refused
"""

from pathlib import Path

from google.adk.agents import LlmAgent
from google.adk.tools.agent_tool import AgentTool

from catalog_tools import estimate_query_cost, lookup_dataset, pipeline_status
from retrieval import load_index

_INDEX = load_index(Path(__file__).parent / "docs")
MODEL = "gemini-2.5-flash"


def search_standards(query: str) -> dict:
    """Search the architecture standards documents for relevant passages.

    Args:
        query: The question or topic to look up.
    """
    results = _INDEX.search(query)
    if not results:
        return {"status": "no_match", "results": []}
    return {"status": "ok", "results": results}


def build_standards_agent() -> LlmAgent:
    """RAG specialist (POC 03), fresh instance per coordinator.

    A sub-agent instance has exactly one parent, so the transfer-style
    and AgentTool-style coordinators each need their own instances.
    """
    return LlmAgent(
        name="standards_agent",
        model=MODEL,
        description=(
            "Answers architecture-standards and governance policy "
            "questions from team documents, with citations. Use for "
            "SLAs, medallion layers, approvals, access and compliance."
        ),
        instruction=(
            "You answer questions about our data-platform and "
            "agent-governance standards. Always call search_standards "
            "first. Answer only from the retrieved passages and cite "
            "the source document and heading for every claim. If search "
            "returns no_match, say the standards do not cover it; never "
            "invent a policy. Transfer back to the coordinator when the "
            "question is about live dataset or pipeline state."
        ),
        tools=[search_standards],
    )


def build_catalog_agent() -> LlmAgent:
    """Tool specialist (POC 01): live catalog/pipeline/cost state."""
    return LlmAgent(
        name="catalog_agent",
        model=MODEL,
        description=(
            "Answers questions about live data-platform state: dataset "
            "metadata and owners, ingestion pipeline status and "
            "freshness, and query cost estimates."
        ),
        instruction=(
            "You answer questions about datasets, ingestion pipeline "
            "status, and query cost using the tools provided — never "
            "invent catalog metadata, pipeline status, or prices. If a "
            "dataset contains PII, mention that access requires "
            "approval. If a pipeline is outside its freshness SLA, say "
            "so plainly and state how late it is. Transfer back to the "
            "coordinator when the question is about standards or policy."
        ),
        tools=[lookup_dataset, pipeline_status, estimate_query_cost],
    )


_COORDINATOR_INSTRUCTION = (
    "You are the front door for a data-platform assistant. You do not "
    "answer domain questions yourself; you delegate. Standards, policy, "
    "governance, SLA-definition and architecture questions go to "
    "standards_agent. Questions about live dataset metadata, pipeline "
    "status/freshness, or query cost go to catalog_agent. If a question "
    "is outside both areas (general knowledge, coding help, personal "
    "topics), politely refuse and say what you can help with. Never "
    "invent standards, catalog metadata, or pipeline state."
)


def build_coordinator() -> LlmAgent:
    """Primary pattern: sub_agents (transfer of control)."""
    return LlmAgent(
        name="data_platform_coordinator",
        model=MODEL,
        description="Routes data-platform questions to specialist agents.",
        instruction=_COORDINATOR_INSTRUCTION,
        sub_agents=[build_standards_agent(), build_catalog_agent()],
    )


def build_agent_tool_coordinator() -> LlmAgent:
    """Alternative pattern: specialists wrapped as AgentTools.

    The coordinator keeps control, calls each specialist like a function,
    and can combine both answers in one response — better when a
    question spans standards *and* live state, at the cost of an extra
    summarisation hop.
    """
    return LlmAgent(
        name="data_platform_coordinator_tools",
        model=MODEL,
        description="Routes data-platform questions to specialist agents.",
        instruction=_COORDINATOR_INSTRUCTION,
        tools=[
            AgentTool(agent=build_standards_agent()),
            AgentTool(agent=build_catalog_agent()),
        ],
    )


root_agent = build_coordinator()
