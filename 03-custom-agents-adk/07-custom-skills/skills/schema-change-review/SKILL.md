---
name: schema-change-review
description: Review a proposed schema or contract change for breaking impact. Use when the user wants to add drop or rename a column, change a data type, alter a table contract, or asks if a schema change will break downstream consumers.
---

# Schema Change Review

## Workflow
1. Classify the change: additive (safe), widening (usually safe), rename/drop/narrowing (breaking).
2. List downstream consumers: pipelines, BI models, ML features, external shares.
3. Check contract terms: nullability, primary/merge keys, partitioning, PII classification.
4. Propose migration: expand-contract (add new, dual-write, migrate readers, drop old) with dates.
5. Require a rollback path and a deprecation window for breaking changes.

## Guardrails
- A rename is a drop plus an add; treat it as breaking, always.
- Never approve a type narrowing without a data-loss scan on production values.
- PII columns need governance sign-off before any widening of access.

## Output format
Change | Breaking? | Consumers affected | Migration plan | Rollback | Approvals needed
