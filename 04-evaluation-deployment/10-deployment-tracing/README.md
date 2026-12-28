# POC 10 — Deployment + tracing (Agent Runtime vs Cloud Run)

Exam domain: Evaluating and deploying agentic workflows (~22%, with POC 05).

## Problem
Where should an ADK agent run, what will it cost, how do you see inside it,
and how do you ship a new version without breaking users?

## Architecture
- `decision.py` — scored matrix (managed sessions/Memory Bank, scaling,
  custom deps, portability, cold start, observability, cost control),
  a rough monthly cost model, health/readiness, and a canary gate
  (promote / hold / rollback on error rate + p95 latency vs baseline).
- `tracing.py` — OpenTelemetry-shaped span recorder: one trace id per
  turn, nested llm/tool spans, token + cost attributes, summary rollup.
  Swap the recorder for an OTLP exporter to Cloud Trace unchanged.
- `Dockerfile` + `cloudrun.yaml` (scale 0-10, /health startup probe,
  non-root) and `agent-runtime.json` (managed sessions, Memory Bank,
  Cloud Trace) — the same agent, both targets.

## How to run
```bash
python3 demo.py
python3 -m unittest discover -s tests -v
```

## Decision rule
Needs managed sessions/Memory Bank and Google-native observability ->
Agent Runtime. Stateless tool agent, custom dependencies, portability, or
tight cost control at low volume -> Cloud Run. The matrix scores are
judgement calls; making them explicit is the point.

## Canary / rollback plan
Deploy new revision at 5% traffic -> watch error rate and p95 vs baseline
for 30 min -> gate decides promote (50% -> 100%), hold, or rollback to the
previous revision (Cloud Run traffic split / Agent Runtime version pin).
Evalset (POC 05) must pass before canary starts.

## Azure -> Google Cloud mapping
Azure Container Apps -> Cloud Run; Azure AI Foundry agent hosting ->
Agent Runtime; Application Insights / Azure Monitor traces -> Cloud Trace
+ Cloud Logging; Azure Front Door weighted routing -> Cloud Run traffic
splitting; ACR -> Artifact Registry.

## What I learned
- Sessions/memory are the deciding factor, not compute price: stateful
  agents pay for managed state or rebuild it badly themselves.
- Token/cost attributes on spans turn "the agent feels expensive" into a
  per-tool number you can optimise.
- A canary gate with two numbers (error rate, p95 ratio) beats a dashboard
  nobody watches during rollout.

## Pending (needs programme credits)
- Deploy to both targets, run POC 05 evalset against the deployed agent,
  export traces to Cloud Trace, measure real cold start + cost.
