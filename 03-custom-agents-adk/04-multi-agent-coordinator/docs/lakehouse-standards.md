# Lakehouse Standards

## Medallion layers
Bronze stores raw ingested data exactly as received, with ingestion
timestamp and source file name. Silver applies deduplication, schema
enforcement and conformed keys. Gold contains business-ready aggregates
and dimensional models. No report may read from Bronze directly.

## Freshness SLAs
Claims and policy datasets must land in Silver within 15 minutes of source
availability. Agent commission data is daily, due by 06:00 IST. A pipeline
missing its SLA twice in a week triggers an architecture review.

## Cost guardrails
Ad-hoc queries scanning more than 10 GB require a partition filter.
Gold tables are clustered by event date. Compute credits are reviewed
weekly; a 20 percent week-on-week increase needs an owner explanation.
