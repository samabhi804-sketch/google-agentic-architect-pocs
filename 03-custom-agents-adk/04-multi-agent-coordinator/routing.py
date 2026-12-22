"""Framework-free intent routing for the multi-agent coordinator POC.

In the live agent, the coordinator LLM decides where to delegate, guided
by each sub-agent's description. This module is the deterministic mirror
of that decision: keyword classification that is unit-testable without a
model, and useful in production as a cheap pre-filter / guardrail in
front of the LLM (and as the expected-route labels for an evalset).

Routes:
- "standards": policy/standards questions -> RAG sub-agent (POC 03)
- "catalog":   dataset/pipeline/cost questions -> tool sub-agent (POC 01)
- "out_of_scope": everything else -> coordinator refuses, delegates nowhere
"""

import re

STANDARDS = "standards"
CATALOG = "catalog"
OUT_OF_SCOPE = "out_of_scope"

_STANDARDS_KEYWORDS = {
    "standard", "standards", "policy", "governance", "approval", "approve",
    "approves", "medallion", "bronze", "silver", "gold", "layer", "layers",
    "sla", "freshness", "guardrail", "guardrails", "retention", "lineage", "pii",
    "access", "permission", "permissions", "rule", "rules", "allowed",
    "must", "requirement", "requirements", "compliance", "audit",
}

_CATALOG_KEYWORDS = {
    "dataset", "table", "owner", "owns", "pipeline", "status", "failed",
    "failure", "late", "cost", "scan", "scanning",
    "rows", "row", "claims", "policy", "commission", "agent_commission",
    "last", "run", "processed", "price", "expensive",
}

# Dataset names are strong catalog signals even without other keywords.
_DATASET_NAMES = {"claims", "agent_commission"}


def _tokens(question: str) -> list[str]:
    return re.findall(r"[a-z0-9_]+", question.lower())


def classify(question: str) -> dict:
    """Classify a question into a route with the evidence behind it.

    Returns {"route": ..., "scores": {...}, "matched": {...}} so tests
    (and logs) can see *why* a route was chosen, not just the label.
    Ties and zero-signal questions are out_of_scope: when in doubt the
    coordinator asks/refuses rather than delegating blindly.
    """
    tokens = set(_tokens(question))
    standards_hits = sorted(tokens & _STANDARDS_KEYWORDS)
    catalog_hits = sorted(tokens & _CATALOG_KEYWORDS)
    # "policy" is both a dataset and a governance word; only count it for
    # standards when a governance-flavoured word is also present.
    if "policy" in standards_hits and not (
        tokens & {"approval", "approve", "approves", "governance", "access",
                  "permission", "permissions", "allowed", "rule", "rules"}
    ):
        standards_hits.remove("policy")

    scores = {STANDARDS: len(standards_hits), CATALOG: len(catalog_hits)}
    # A bare dataset name signals catalog only when no standards word
    # frames the question ("freshness SLA for claims" is a standards
    # question about a dataset, not a live-state question).
    if tokens & _DATASET_NAMES and not standards_hits:
        scores[CATALOG] += 1

    if scores[STANDARDS] == scores[CATALOG]:
        route = OUT_OF_SCOPE
    elif scores[STANDARDS] > scores[CATALOG]:
        route = STANDARDS
    else:
        route = CATALOG

    return {
        "route": route,
        "scores": scores,
        "matched": {STANDARDS: standards_hits, CATALOG: catalog_hits},
    }


def route_question(question: str) -> str:
    """Convenience wrapper returning just the route label."""
    return classify(question)["route"]
