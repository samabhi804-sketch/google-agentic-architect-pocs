"""Catalog tools the low-code config binds to (same shape as POC 01)."""
CATALOG = {
    "policy": {"owner": "insurance-data", "rows": 1200000, "freshness": "T+15m"},
    "claims": {"owner": "claims-data", "rows": 8400000, "freshness": "T+15m"},
}
PIPELINES = {
    "policy_load": {"status": "succeeded", "duration_min": 12, "stage": "gold"},
    "claims_load": {"status": "failed", "duration_min": 31, "stage": "silver"},
}

def lookup_dataset(dataset):
    if dataset not in CATALOG:
        return {"dataset": dataset, "owner": "unknown", "rows": 0, "freshness": "n/a"}
    return {"dataset": dataset, **CATALOG[dataset]}

def pipeline_status(pipeline):
    return {"pipeline": pipeline, **PIPELINES.get(
        pipeline, {"status": "unknown", "duration_min": 0, "stage": "n/a"})}

def estimate_query_cost(dataset):
    rows = CATALOG.get(dataset, {}).get("rows", 0)
    return {"dataset": dataset, "credits": round(rows / 1_000_000, 2)}

TOOLS = {"lookup_dataset": lookup_dataset, "pipeline_status": pipeline_status,
         "estimate_query_cost": estimate_query_cost}
