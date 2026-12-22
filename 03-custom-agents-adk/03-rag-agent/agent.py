"""RAG POC: an architecture-standards assistant grounded in local docs.

Exam domain: Developing custom agents (~33%).
Concepts demonstrated:
- Retrieval as a tool: the model decides when to search, the tool returns
  ranked chunks with sources
- Grounding guardrails: answer only from retrieved text, cite the source
  heading, and say so plainly when retrieval finds nothing relevant
- The local TF-IDF index stands in for Agent Search / Vector Search;
  swapping in embeddings changes retrieval.py, not the agent

Run it (needs a Gemini API key or Google Cloud project):
    pip install -r requirements.txt
    export GOOGLE_API_KEY=...
    adk run .   /   adk web

Try asking:
    "What is the freshness SLA for claims data?"
    "Who approves an agent writing to production?"
    "What is our policy on cafeteria lunch menu?"   (should refuse: not in docs)
"""

from pathlib import Path

from google.adk.agents import LlmAgent

from retrieval import load_index

_INDEX = load_index(Path(__file__).parent / "docs")


def search_standards(query: str) -> dict:
    """Search the architecture standards documents for relevant passages.

    Args:
        query: The question or topic to look up.
    """
    results = _INDEX.search(query)
    if not results:
        return {"status": "no_match", "results": []}
    return {"status": "ok", "results": results}


root_agent = LlmAgent(
    name="architecture_standards_assistant",
    model="gemini-2.5-flash",
    description="Answers architecture-standards questions from team documents, with citations.",
    instruction=(
        "You answer questions about our data-platform and agent-governance "
        "standards. Always call search_standards first. Answer only from "
        "the retrieved passages and cite the source document and heading "
        "for every claim. If search returns no_match, say the standards "
        "do not cover it; never invent a policy."
    ),
    tools=[search_standards],
)
