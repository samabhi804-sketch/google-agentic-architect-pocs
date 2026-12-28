---
name: cost-optimisation-review
description: Review warehouse or lakehouse spend and find savings. Use when the user asks why the bill is high, wants cost optimisation, credits are burning, queries are expensive, or asks to cut Snowflake Databricks or BigQuery cost.
---

# Cost Optimisation Review

## Workflow
1. Split spend: compute, storage, data transfer, idle/oversized warehouses or clusters.
2. Rank top 10 queries/jobs by cost; check full scans, missing partition pruning, repeated identical queries.
3. Check scheduling waste: hourly jobs nobody reads, dev clusters running overnight, no auto-suspend.
4. Estimate each saving with scripts/estimate_saving.py before recommending it.
5. Recommend in order: stop waste, right-size, cache/materialise, re-architect (last).

## Guardrails
- Never trade an SLA for a saving without naming the latency cost.
- Quote ranges, not false precision; state the assumption behind every number.
- No saving counts if it just moves cost to another team's bill.

## Output format
Finding | Monthly saving (range) | Effort | Risk/SLA impact | Evidence query
