"""POC 01-style catalog tools, vendored so this POC stands alone.

drop_dataset is the deliberately irreversible tool: it exists so the
approval gate and admin-only allowlist have something real to guard.
It only mutates this in-memory dict.
"""

_CATALOG = {
    "policy": {"table": "insurance.policy", "owner": "data-platform",
               "pii": True, "contact": "owner@example.com"},
    "claims": {"table": "insurance.claims", "owner": "data-platform",
               "pii": True, "contact": "claims@example.com"},
    "agent_commission": {"table": "insurance.agent_commission",
                         "owner": "finance-data", "pii": False,
                         "contact": "finance@example.com"},
}


def lookup_dataset(dataset: str) -> dict:
    """Look up catalog metadata for a dataset by name."""
    key = dataset.strip().lower()
    if key not in _CATALOG:
        return {"error": f"Unknown dataset '{dataset}'",
                "available": sorted(_CATALOG)}
    return dict(_CATALOG[key])


def pipeline_status(dataset: str) -> dict:
    """Get ingestion pipeline status for a dataset."""
    key = dataset.strip().lower()
    if key not in _CATALOG:
        return {"error": f"No pipeline for '{dataset}'"}
    return {"dataset": key, "status": "success", "last_run_minutes_ago": 9}


def estimate_query_cost(rows_scanned: int) -> dict:
    """Estimate BigQuery-style on-demand query cost (~1 KB per row)."""
    tb = rows_scanned * 1024 / 1e12
    return {"rows_scanned": rows_scanned, "tb_scanned_approx": round(tb, 4),
            "cost_usd_approx": round(tb * 6.25, 4)}


def drop_dataset(dataset: str) -> dict:
    """IRREVERSIBLE: drop a dataset. Admin + human approval only."""
    key = dataset.strip().lower()
    if key not in _CATALOG:
        return {"error": f"Unknown dataset '{dataset}'"}
    del _CATALOG[key]
    return {"dropped": key}
