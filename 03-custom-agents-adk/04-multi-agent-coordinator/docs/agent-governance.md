# Agent Governance Standard

## Principle
The model proposes; deterministic systems dispose. An agent may recommend
an action, but identity checks, tool allowlists and approval gates decide
whether it runs.

## Identity and access
Every agent runs under its own service identity with least-privilege
permissions. Read-only is the default. Write access to production data
requires a named human approver and an expiry date.

## Approvals
Irreversible actions, external communications and spending above a set
threshold always require human approval. Every tool call is traced with
the agent identity, inputs and outcome, and traces are retained for audit.

## Evaluation
No agent reaches production without an evalset covering its main tasks,
refusal cases and prompt-injection attempts. Evals rerun on every prompt
or model change.
