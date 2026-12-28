"""Vendored from 01-first-adk-agent/tools.py for offline ground truth.

Tools for the first ADK POC: a data-platform assistant.

The tools are plain Python functions with type hints and docstrings.
ADK turns each function into a tool the LLM can call: the docstring
becomes the tool description and the type hints become the argument
schema. Keeping tools as ordinary functions means they can be unit
tested without a model, an API key, or ADK itself.

In production these would call BigQuery / Databricks / a data catalog
API. Here they read a small in-memory catalog so the POC runs anywhere.
"""

# A tiny stand-in for a data catalog (Unity Catalog / Dataplex in real life).
_CATALOG = {
    "policy": {
        "table": "insurance.policy",
        "description": "Policy administration: one row per policy, riders and coverages nested.",
        "owner": "data-platform",
        "freshness_sla_minutes": 15,
        "row_count_approx": 48_000_000,
        "pii": True,
    },
    "claims": {
        "table": "insurance.claims",
        "description": "Claims processing events, updated as claims move through adjudication.",
        "owner": "data-platform",
        "freshness_sla_minutes": 15,
        "row_count_approx": 12_500_000,
        "pii": True,
    },
    "agent_commission": {
        "table": "insurance.agent_commission",
        "description": "Agent commission records streamed from the ledger system.",
        "owner": "finance-data",
        "freshness_sla_minutes": 60,
        "row_count_approx": 3_200_000,
        "pii": False,
    },
}

_PIPELINES = {
    "policy": {"status": "success", "last_run_minutes_ago": 9, "rows_processed": 182_340},
    "claims": {"status": "success", "last_run_minutes_ago": 12, "rows_processed": 44_902},
    "agent_commission": {"status": "failed", "last_run_minutes_ago": 74, "rows_processed": 0},
}


def lookup_dataset(dataset: str) -> dict:
    """Look up a dataset in the data catalog by name.

    Args:
        dataset: Dataset name, e.g. "policy", "claims", "agent_commission".

    Returns:
        Catalog metadata for the dataset, or an error dict listing
        the datasets that exist.
    """
    key = dataset.strip().lower()
    if key not in _CATALOG:
        return {"error": f"Unknown dataset '{dataset}'", "available": sorted(_CATALOG)}
    return _CATALOG[key]


def pipeline_status(dataset: str) -> dict:
    """Get the latest ingestion pipeline status for a dataset.

    Args:
        dataset: Dataset name, e.g. "policy", "claims", "agent_commission".

    Returns:
        Status, minutes since last run, and rows processed. Includes
        whether the dataset is inside its freshness SLA.
    """
    key = dataset.strip().lower()
    if key not in _PIPELINES:
        return {"error": f"No pipeline for '{dataset}'", "available": sorted(_PIPELINES)}
    result = dict(_PIPELINES[key])
    sla = _CATALOG[key]["freshness_sla_minutes"]
    result["freshness_sla_minutes"] = sla
    result["within_sla"] = (
        result["status"] == "success" and result["last_run_minutes_ago"] <= sla
    )
    return result


def estimate_query_cost(rows_scanned: int, price_per_tb_usd: float = 6.25) -> dict:
    """Estimate the cost of a BigQuery-style on-demand query.

    Args:
        rows_scanned: Number of rows the query will scan.
        price_per_tb_usd: On-demand price per TB scanned (default is
            BigQuery's list price at time of writing).

    Returns:
        Estimated bytes scanned (assuming ~1 KB per row) and cost in USD.
    """
    if rows_scanned < 0:
        return {"error": "rows_scanned must be non-negative"}
    tb = rows_scanned * 1024 / 1e12
    return {"rows_scanned": rows_scanned, "tb_scanned_approx": round(tb, 4),
            "cost_usd_approx": round(tb * price_per_tb_usd, 4)}
