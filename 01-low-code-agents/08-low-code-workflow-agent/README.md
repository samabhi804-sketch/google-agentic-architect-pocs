# POC 08 — Low-code workflow agent (declarative config, compiled)

Exam domain: Building agents using low-code tools (~13%).

## Problem
Most enterprise agents are not code: they are a canvas in Gemini Enterprise /
Workflow Builder — intents, tool bindings, conditions, guardrails. What does
that canvas actually compile to, and where does it hit its limits vs ADK?

## Architecture
`agent.json` is the canvas exported as config: intents with trigger phrases,
a tool binding per intent, an optional condition branch, response templates,
and guardrails (tool allowlist, approval-required tools, max steps).
`compiler.py` validates the config (unknown/non-allowlisted tools, duplicate
intents, incomplete conditions all fail fast), then runs
intent -> approval gate -> tool -> condition -> templated response, with a
trace. Intent matching is phrase overlap, standing in for builder NLU.
Tools are the POC 01 catalog tools, so low-code and ADK versions are directly
comparable.

## How to run
```bash
python3 demo.py
python3 -m unittest discover -s tests -v
```

## Low-code vs ADK — when each wins
| | Low-code (Gemini Enterprise / Workflow Builder) | ADK (POC 01-07) |
|---|---|---|
| Author | Business analyst, hours | Engineer, days |
| Logic | Linear flow + conditions | Loops, sub-agents, custom callbacks |
| Tools | Prebuilt connectors, simple APIs | Any Python, MCP, A2A |
| Memory/state | Session basics | Sessions, Memory Bank, skills |
| Governance | Platform guardrails | POC 06-style custom policy |
| Versioning/test | Export config, limited unit tests | Git, evalsets (POC 05), CI |
| Escape hatch | Rebuild in code | — |
Rule of thumb: FAQ/lookup/approval flows -> low-code. Multi-agent,
stateful, evaluated, or regulated -> ADK. Prototype low-code, graduate to
ADK when the flow needs a loop the canvas cannot draw.

## Azure -> Google Cloud mapping
Copilot Studio / Power Automate flows -> Gemini Enterprise / Workflow
Builder; Azure AI Foundry prompt agents -> Agent Builder; Logic Apps
conditions -> workflow condition steps; managed connectors -> prebuilt
data-store/tool connectors.

## What I learned
- The config *is* the program: validating it like code (allowlist, schema)
  catches the same class of errors a compiler would.
- Guardrails belong in config, not prompts: approval-required tools and
  step caps are enforceable precisely because the flow is declarative.
- The ceiling is expressiveness, not quality: no dynamic tool choice,
  no sub-agent delegation, templates instead of reasoning.

## Pending (needs programme credits)
- Rebuild this config in the real Gemini Enterprise / Workflow Builder
  canvas and compare behaviour; connect a real data store.
- Live model run; measure intent-match accuracy vs phrase overlap.
