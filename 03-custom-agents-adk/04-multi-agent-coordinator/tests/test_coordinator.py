import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from catalog_tools import estimate_query_cost, lookup_dataset, pipeline_status
from routing import CATALOG, OUT_OF_SCOPE, STANDARDS, classify, route_question


# --- routing classification (deterministic mirror of delegation) ---

def test_standards_questions_route_to_rag():
    assert route_question("What is the freshness SLA for claims data?") == STANDARDS
    assert route_question("Who approves an agent writing to production?") == STANDARDS
    assert route_question("Explain the medallion bronze silver gold layers") == STANDARDS


def test_catalog_questions_route_to_tools():
    assert route_question("Is the agent_commission pipeline within its SLA?") == CATALOG
    assert route_question("Who owns the claims dataset?") == CATALOG
    assert route_question("What would scanning 50 million rows cost?") == CATALOG


def test_out_of_scope_questions_refused():
    assert route_question("Write me a poem about monsoon in Pune") == OUT_OF_SCOPE
    assert route_question("What is the capital of France?") == OUT_OF_SCOPE


def test_classify_explains_itself():
    result = classify("Who approves production access under governance policy?")
    assert result["route"] == STANDARDS
    assert result["scores"][STANDARDS] > result["scores"][CATALOG]
    assert "governance" in result["matched"][STANDARDS]


# --- RAG sub-agent tool (vendored POC 03 retrieval) ---

def test_search_standards_returns_cited_chunks():
    from agent import search_standards

    result = search_standards("freshness SLA for claims data")
    assert result["status"] == "ok"
    assert result["results"][0]["source"] == "lakehouse-standards.md"
    assert result["results"][0]["heading"] == "Freshness SLAs"


def test_search_standards_no_match_refusal_path():
    from agent import search_standards

    assert search_standards("cafeteria lunch menu") == {
        "status": "no_match",
        "results": [],
    }


# --- catalog sub-agent tools (vendored POC 01) ---

def test_catalog_tools():
    assert lookup_dataset("claims")["owner"] == "data-platform"
    assert "error" in lookup_dataset("nope")
    status = pipeline_status("agent_commission")
    assert status["status"] == "failed" and status["within_sla"] is False
    assert estimate_query_cost(50_000_000)["cost_usd_approx"] > 0
    assert "error" in estimate_query_cost(-1)


# --- coordinator construction (both delegation patterns) ---

def test_coordinator_wires_both_sub_agents():
    from agent import build_coordinator

    coordinator = build_coordinator()
    assert [a.name for a in coordinator.sub_agents] == [
        "standards_agent",
        "catalog_agent",
    ]
    for sub in coordinator.sub_agents:
        assert sub.description  # description is what routing reads
        assert sub.parent_agent is coordinator
        assert sub.tools  # each specialist actually has its tools


def test_coordinator_instruction_has_refusal_guardrail():
    from agent import build_coordinator

    instruction = build_coordinator().instruction.lower()
    assert "refuse" in instruction
    assert "never invent" in instruction


def test_agent_tool_variant_wraps_specialists_as_tools():
    from agent import build_agent_tool_coordinator

    coordinator = build_agent_tool_coordinator()
    assert coordinator.sub_agents == []
    assert [t.name for t in coordinator.tools] == [
        "standards_agent",
        "catalog_agent",
    ]
