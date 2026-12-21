# POC 01 — First ADK Agent: Data-Platform Assistant

**Exam domain:** Developing custom agents (~33%)
**Status:** Code complete, tools unit-tested. Live model run pending API key / Google Skills credits.

## Problem

Data teams answer the same questions all day: *What is this dataset? Who owns
it? Is the pipeline fresh? What will this query cost?* This POC builds a small
agent that answers those questions by calling tools instead of guessing — the
core pattern behind every enterprise agent.

## Architecture

```
User question
     │
     ▼
LlmAgent (gemini-2.5-flash) ── instruction: role, scope, guardrails
     │  decides which tool to call
     ├── lookup_dataset()       → data catalog metadata (owner, SLA, PII flag)
     ├── pipeline_status()      → last run, rows processed, within-SLA check
     └── estimate_query_cost()  → BigQuery-style on-demand cost estimate
```

Design choices worth noting for the exam:

- **Tools are plain Python functions.** ADK derives the tool schema from type
  hints and the description from the docstring. Ordinary functions are unit
  testable without a model — see `tests/`.
- **Small model on purpose.** Tool routing and factual summarisation do not
  need a frontier model; `gemini-2.5-flash` keeps latency and cost down.
  Model selection (LLM vs SLM, hosted vs self-hosted) is an explicit exam topic.
- **Guardrails live in the instruction, enforcement lives in tools.** The agent
  is told never to invent metadata and to flag PII; the tools return structured
  errors with valid options instead of failing silently.
- **Read-only by design.** No tool can modify data — the least-privilege
  starting point for any enterprise agent.

## How to run

```bash
cd 03-custom-agents-adk/01-first-adk-agent
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# Tool tests (no API key needed)
python -m unittest discover -s tests

# Live agent (needs a Gemini API key from Google AI Studio,
# or Google Cloud credentials once Skills credits are active)
export GOOGLE_API_KEY=...
adk run .     # CLI chat
adk web       # browser UI
```

Try: *"What is the claims dataset and who owns it?"* ·
*"Is the agent_commission pipeline within its freshness SLA?"* ·
*"Roughly what would scanning 50 million rows cost?"*

## What I learned

- An ADK agent is mostly three decisions: model, instruction, tools.
- Docstrings are API design — the model reads them to choose tools, so vague
  docstrings cause wrong tool calls.
- Structured error returns (`{"error": ..., "available": [...]}`) let the
  agent recover gracefully instead of hallucinating.

## Next steps

- Swap the in-memory catalog for BigQuery `INFORMATION_SCHEMA` / Dataplex
- Add sessions and Memory Bank (remember the user's team and datasets)
- Add an ADK evalset with golden questions (POC in `04-evaluation-deployment/`)
