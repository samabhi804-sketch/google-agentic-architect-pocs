import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from retrieval import chunk_markdown, load_index, tokenize

DOCS = Path(__file__).resolve().parents[1] / "docs"


def test_chunking_keeps_headings():
    chunks = chunk_markdown("x.md", "# Title\nintro\n## Part\nbody text")
    assert [(c.heading, c.text) for c in chunks] == [
        ("Title", "intro"),
        ("Part", "body text"),
    ]


def test_tokenize_drops_stopwords():
    assert tokenize("What is the SLA for claims?") == ["sla", "claims"]


def test_freshness_question_finds_sla_chunk():
    results = load_index(DOCS).search("freshness SLA for claims data")
    assert results
    assert results[0]["heading"] == "Freshness SLAs"
    assert "15 minutes" in results[0]["text"]


def test_governance_question_finds_approvals():
    results = load_index(DOCS).search("human approval irreversible actions")
    assert results
    assert results[0]["source"] == "agent-governance.md"


def test_irrelevant_question_returns_no_match():
    assert load_index(DOCS).search("cafeteria lunch menu") == []


def test_results_carry_citation_source():
    results = load_index(DOCS).search("medallion bronze silver gold layers")
    assert results
    assert results[0]["source"] == "lakehouse-standards.md"
    assert 0 < results[0]["score"] <= 1
