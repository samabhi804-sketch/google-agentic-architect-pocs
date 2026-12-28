---
name: pipeline-incident-triage
description: Triage a failed or late data pipeline. Use when the user says a pipeline failed, a job is late, data is stale, SLA breached, freshness alert, or asks why a load did not arrive.
---

# Pipeline Incident Triage

## Workflow
1. Identify pipeline, expected SLA, last successful run, and blast radius (downstream tables/reports).
2. Classify: source late, schema break, compute/resource, permission, code defect, or downstream block.
3. Check the last 3 runs before theorising; one failure is noise, a trend is a cause.
4. Decide: rerun (idempotent only), backfill window, escalate to source owner, or roll back.
5. State user impact in business terms, not job ids.

## Guardrails
- Never rerun a non-idempotent load without confirming dedupe/merge keys.
- Never backfill over a closed finance period without owner approval.
- Do not declare root cause from a single log line; label confidence.

## Output format
Severity | Pipeline | SLA impact | Likely cause (confidence) | Action + owner | Next update time

## References
Load references/severity-matrix.md when severity or escalation path is disputed.
