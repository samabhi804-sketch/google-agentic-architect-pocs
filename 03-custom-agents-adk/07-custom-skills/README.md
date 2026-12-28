# POC 07 — Custom Skills

Exam domain: Developing custom agents with ADK (~33%).

## Problem
A data-architect agent needs many playbooks (incident triage, cost review,
schema review, ...). Pasting every playbook into the system prompt bloats
context, costs tokens on every turn, and dilutes attention — the model
follows the wrong procedure more often. Custom skills fix this with
**progressive disclosure**: expertise lives in files, loaded on demand.

## Architecture
```
skills/
  pipeline-incident-triage/   SKILL.md + references/severity-matrix.md
  cost-optimisation-review/   SKILL.md + scripts/estimate_saving.py
  schema-change-review/       SKILL.md
skill_registry.py   discover, validate, route, disclose, budget (framework-free)
agent.py            ADK LlmAgent: Level 1 catalog in instruction + load_skill tool
demo.py             offline routing + token-budget demo
tests/              15 tests
```

Disclosure levels:
- **Level 1** — name + trigger description per skill, always in prompt.
- **Level 2** — SKILL.md body (workflow, guardrails, output format),
  loaded only when a request matches.
- **Level 3** — references/ and scripts/ inside a skill, loaded/executed
  only when the body points to them.

The router in `skill_registry.py` is a deterministic TF-IDF mirror of the
model's Level 1 matching, so routing is unit-testable and can seed eval
labels (POC 05). `budget()` quantifies tokens saved vs load-everything.

## Skill authoring rules (enforced by validate())
- `name`: kebab-case, unique. `description`: 40–400 chars, must contain
  trigger phrases ("Use when the user says ...") — it is the routing key.
- Body: workflow steps, guardrails, output format. One job per skill.
- Deep detail goes in references/, computation in scripts/, not the body.

## Azure → Google Cloud mapping
| Azure habit | Google Cloud / ADK equivalent |
|---|---|
| Prompt Flow / Semantic Kernel plugins in prompt | ADK tools + skills loaded on demand |
| Azure AI Search over runbooks | references/ today; Agent Search / RAG (POC 03) at scale |
| Logic Apps runbook steps | SKILL.md workflow + scripts/ helpers |
| APIM policy guardrails | Skill guardrails + POC 06 governance layer |

## Run
```
python3 demo.py                      # offline: routing + budget
python3 -m pytest tests/ -q          # 15 tests
pip install -r requirements.txt      # live agent (needs GOOGLE_API_KEY)
adk run .
```

## What I learned
- The description is the product: routing quality is decided by trigger
  phrases, not by body quality. Write descriptions from user utterances.
- Disclosure savings grow with skill count; at 3 skills it is already
  material, at 30 it is the difference between usable and bloated.
- Scripts beat prose for arithmetic: the cost skill computes, not guesses.

## Pending
- Live model run (needs Gemini API key / programme credits): does the
  model call load_skill reliably, or answer from Level 1 alone?
- Skill-routing evalset in POC 05 format; misroute rate as a metric.
- Production registry: versioning, ownership, review gate for skill edits
  (a skill edit is a behaviour change), usage telemetry per skill.
