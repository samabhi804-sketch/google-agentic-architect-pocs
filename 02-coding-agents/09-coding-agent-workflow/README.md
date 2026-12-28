# POC 09 — Coding-agent workflow (spec -> plan -> scaffold -> test -> review -> iterate)

Exam domain: Using coding agents for application development (~17%).

## Problem
Coding agents (Antigravity, Agents CLI, Gemini Code Assist) ship code fast,
but the value is in the loop around them: a spec they cannot drift from,
instructions (AGENTS.md), tests as the contract, and a review gate before
merge. This POC makes that loop explicit and runnable offline.

## Architecture
- `spec.md` — the contract: a stdlib pipeline-status API.
- `AGENTS.md` — standing instructions for the coding agent.
- `coding_loop.py` — deterministic generator standing in for the model:
  decomposes the spec into a plan, scaffolds `service.py` + tests, runs
  them, applies a review gate (tests pass, no secrets, stdlib only, small
  diff), and iterates. V1 misses the unknown-pipeline 404; the failing
  test forces a targeted fix to the code, not the test. Iteration 2 ships.

## How to run
```bash
python3 demo.py
python3 -m unittest discover -s tests -v
```

## Azure -> Google Cloud mapping
GitHub Copilot / Azure DevOps agents -> Gemini Code Assist / Antigravity;
Copilot instructions files -> AGENTS.md / GEMINI.md; Azure Pipelines PR
checks -> Cloud Build triggers + review gate; Codespaces -> Cloud
Workstations.

## What I learned
- Tests are the steering wheel: the loop only converged because the spec
  was executable. Vague spec -> confident wrong code.
- AGENTS.md constraints (stdlib only, fix code not tests, small diffs) are
  cheaper than reviewing them back in afterwards.
- The review gate must be mechanical where possible (secrets scan, dep
  check, diff size) so human review spends attention on design.

## Pending (needs programme credits)
- Run the same spec through Antigravity / Agents CLI live and compare
  iterations, diff quality, and where the human had to intervene.
- Add a reviewer-agent pass and PR creation to the loop.
