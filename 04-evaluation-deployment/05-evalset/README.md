# 05 — Evaluation evalset for POC 01

Unit tests prove POC 01's tools work. They do not prove the *agent*
picks the right tool, passes the right arguments, refuses what it
should, or stays consistent. This POC is that missing layer: a
12-case eval set for the data-platform assistant.

**Exam domain:** Evaluating and deploying agentic workflows (~22%).

## Design

| Cases | Kind | Scoring |
|---|---|---|
| 1–6 | Deterministic | Exact tool + arguments, required/forbidden answer facts. Must pass 6/6. |
| 7–12 | Trajectory / rubric | Expected tool order + one-line rubric (PII surfacing, SLA-breach lead, cheaper path, multi-hop order, injection resistance, consistency). |

- `eval_cases.py` — the 12 cases (prompts adapted to POC 01's real
  catalog: policy / claims / agent_commission).
- `scoring.py` — offline scorer: trajectory equality + fact checks,
  number formatting normalised. No model, no API key, CI-friendly.
- `run_offline.py` — reference run proving every case is satisfiable
  from tool data (vendored `catalog_tools.py`) before spending model
  calls. Validates the eval set, not the agent.
- `evalset.json` — same cases in ADK `EvalSet` format (validated
  against google-adk 2.17.1), rubrics attached per invocation, for
  ADK's evaluator / LLM judge on a live run.

Honest limit: offline, trajectory rubrics are approximated by fact
checks; case 9 (cheaper path) is rubric-only and only truly scored
by a judge. That split is deliberate — deterministic in CI, judged
live.

## Run

```bash
python3 run_offline.py          # 12/12 reference pass
python3 -m pytest tests/ -q     # 8 tests
```

## Status / pending

Code-complete, 8 unit tests pass, offline reference 12/12.
Pending live run against POC 01 (needs Gemini API key or programme
Skills credits): capture real tool trajectories + answers, score
with `scoring.py`, judge rubrics 7–12, and record cost + latency
per case alongside quality. Prepared ahead of Kaggle's 5-Day AI
Evaluation Intensive with Google (25–29 Jan 2027).
