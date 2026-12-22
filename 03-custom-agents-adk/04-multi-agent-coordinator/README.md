# 04 — Multi-Agent Coordinator

One front door, two specialists: a coordinator agent that delegates
standards questions to a RAG sub-agent (POC 03) and live data questions
to a catalog/tool sub-agent (POC 01), and refuses everything else.

**Exam domain:** Developing custom agents (~33%).

## Architecture

```
                        ┌─────────────────────────────┐
   user question ──────▶│  data_platform_coordinator  │
                        │  (gemini-2.5-flash)         │
                        │  routes, never answers      │
                        └──────┬──────────────┬───────┘
              standards/policy │              │ live state
                               ▼              ▼
                    ┌────────────────┐ ┌────────────────┐
                    │ standards_agent│ │ catalog_agent  │
                    │ (RAG, POC 03)  │ │ (tools, POC 01)│
                    │ search_standards│ │ lookup_dataset │
                    │  TF-IDF index  │ │ pipeline_status│
                    │  over docs/    │ │ estimate_cost  │
                    └────────────────┘ └────────────────┘

   out-of-scope ──▶ coordinator refuses, delegates nowhere
```

Routing is driven by each sub-agent's `description` — in ADK the
coordinator LLM reads descriptions to decide where to transfer, so
descriptions are written as routing rules, not marketing copy.
`routing.py` is the deterministic mirror of that decision (keyword
classification): unit-testable without a model, usable as a cheap
pre-filter/guardrail, and the source of expected-route labels for a
future evalset.

## Delegation patterns compared

| | `sub_agents` (primary) | `AgentTool` (alternative) |
|---|---|---|
| Control | Transfers to specialist; it talks to the user | Coordinator keeps control; specialist is a function call |
| Combining answers | One specialist per turn | Coordinator can call both and merge |
| Latency/cost | One hop | Extra summarisation hop |
| Best for | Clean either/or routing, long specialist conversations | Questions spanning standards *and* live state |

Both are implemented: `build_coordinator()` (transfer) is the
`root_agent`; `build_agent_tool_coordinator()` wraps the same
specialists as tools. Each gets fresh sub-agent instances — an ADK
agent instance has exactly one parent.

## Status

Code-complete. 10 unit tests pass: routing classification (standards /
catalog / out-of-scope, with evidence), RAG tool cited chunks and
no-match refusal, catalog tools, coordinator wiring for both patterns,
and the refusal guardrail in the coordinator instruction. ADK APIs
(`sub_agents`, `AgentTool`) verified against google-adk 2.17.1.
Not yet run against a live model; needs a Gemini API key or programme
Skills credits. MCP tool connections and A2A exposure of a sub-agent
remain pending (capstone scope).

## Run

```bash
pip install -r requirements.txt
export GOOGLE_API_KEY=...
adk run .   # or: adk web
```

Try: "What is the freshness SLA for claims data?" (→ standards),
"Is the agent_commission pipeline within SLA?" (→ catalog),
"Write me a poem about monsoon in Pune" (→ refused).
