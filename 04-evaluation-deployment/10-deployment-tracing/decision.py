"""Agent Runtime vs Cloud Run: scored decision + cost model + canary gate."""

# Scores 1-5, higher is better for an ADK agent workload. Judgement calls,
# documented in README; the model makes trade-offs explicit, not magic.
MATRIX = {
    "agent_runtime": {"managed_sessions": 5, "memory_bank": 5, "scaling": 4,
                      "custom_deps": 2, "portability": 2, "cold_start": 4,
                      "observability": 5, "cost_control": 3},
    "cloud_run":     {"managed_sessions": 2, "memory_bank": 1, "scaling": 5,
                      "custom_deps": 5, "portability": 5, "cold_start": 3,
                      "observability": 3, "cost_control": 5},
}
WEIGHTS = {"managed_sessions": 2, "memory_bank": 2, "scaling": 1,
           "custom_deps": 1, "portability": 1, "cold_start": 1,
           "observability": 2, "cost_control": 1}

def score(platform):
    return sum(MATRIX[platform][k] * WEIGHTS[k] for k in WEIGHTS)

def recommend(needs_managed_memory=True):
    if not needs_managed_memory:
        return "cloud_run"  # stateless tool agent: portability + cost win
    return max(MATRIX, key=score)

def monthly_cost(platform, requests, avg_seconds=2.0, memory_gb=1.0):
    """Rough model, USD/month. Illustrative rates, not a quote."""
    if platform == "cloud_run":  # per vCPU-second + request fee, scale to zero
        return round(requests * avg_seconds * 0.000024 * memory_gb
                     + requests * 0.0000004, 2)
    # Agent Runtime: per-request + session storage, less idle saving
    return round(requests * 0.00008 + 5.0, 2)

def canary_decision(error_rate, p95_ms, baseline_p95_ms, max_error=0.01):
    if error_rate > max_error:
        return "rollback"
    if p95_ms > baseline_p95_ms * 1.5:
        return "hold"
    return "promote"

def health(dependencies_ok=True):
    return {"status": "ok" if dependencies_ok else "degraded",
            "ready": dependencies_ok}
