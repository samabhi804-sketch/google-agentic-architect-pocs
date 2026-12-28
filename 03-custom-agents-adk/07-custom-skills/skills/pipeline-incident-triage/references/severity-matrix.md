# Severity matrix (Level 3 reference, loaded on demand)

| Sev | Signal | Escalate to | Update cadence |
|---|---|---|---|
| S1 | Regulatory/finance report blocked | Data platform lead + business owner | 30 min |
| S2 | Gold table stale past SLA, workaround exists | Pipeline owner | 2 hours |
| S3 | Bronze/silver late, gold still fresh | On-call engineer | Next business day |
| S4 | Cosmetic DQ warning, no consumer impact | Backlog | Weekly review |

Rule: severity follows consumer impact, not how red the dashboard looks.
