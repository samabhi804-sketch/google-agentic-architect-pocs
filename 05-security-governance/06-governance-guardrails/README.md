# 06 — Governance guardrails for agent tool calls

POC 01's assistant can call any tool the model picks, with any
arguments, as often as it likes. In an enterprise that is the whole
risk surface. This POC puts a policy layer between the model proposing
a tool call and the tool actually running — the controls an architect
is asked about in a security review, built offline and unit-tested.

**Exam domain:** Securing and governing agentic workflows (~15%).

## Architecture

```
user -> LlmAgent (proposes tool call)
            |
   before_tool_callback  ->  Governor.check()
            |                  1 kill switch
            |                  2 role allowlist + scope (least privilege)
            |                  3 prompt-injection screen on arguments
            |                  4 human approval: irreversible / expensive
            |                  5 session + repeat-loop caps
            +-- denied -> structured refusal to model (tool never runs)
            +-- allowed -> tool runs on PII-redacted args
   after_tool_callback   ->  PII redaction on the response
   every decision        ->  audit log, one JSON line, args hashed
```

- `governance.py` — framework-free policy engine (`Governor`).
  Roles: `analyst` (read + cost estimate) vs `admin` (+ `drop_dataset`).
  Each tool needs a scope (`catalog:read`, `cost:estimate`,
  `catalog:write`); a role must hold it. `drop_dataset` always needs a
  human approval token; `estimate_query_cost` needs one above
  100M rows. Redaction masks email, Indian mobile and PAN-like values.
- `catalog_tools.py` — POC 01-style tools vendored, plus the
  deliberately irreversible `drop_dataset` for the gate to guard.
- `agent.py` — ADK wiring. Verified against google-adk 2.17.1:
  `before_tool_callback(tool, args, tool_context)` returning a dict
  skips the tool and uses the dict as its response; `None` proceeds.
  Role is read from session state — in production set from the
  authenticated identity, never from model output.
- `demo.py` — every control firing, offline.

Design choices worth defending in an interview: deny by default and
check cheapest/most-absolute controls first; a denial returns a
structured reason the model can explain instead of an exception it
might blindly retry; audit logs store a hash of arguments, so the log
itself does not become a PII store; caps bound both cost and loops.

## Azure → Google Cloud mapping

| Concern | Azure (my background) | Google Cloud target |
|---|---|---|
| Agent identity | Entra ID managed identity + RBAC | Agent Identity + least-privilege IAM |
| Tool/API mediation | APIM policies, Private Endpoints | Agent Gateway |
| Prompt / data screening | AI Content Safety, Purview DLP | Model Armor, Sensitive Data Protection |
| Approval for irreversible actions | Logic Apps / Teams approval flow | Human-in-the-loop approval in the agent workflow |
| Audit + tracing | Azure Monitor, Application Insights | Cloud Logging audit logs, Cloud Trace |

## Run

```bash
python3 demo.py                 # all controls, offline, no API key
python3 -m pytest tests/ -q     # 14 tests
pip install -r requirements.txt # only for agent.py (ADK wiring)
```

## What I learned

- ADK callbacks are a clean policy seam: one `before_tool_callback`
  governs every tool, so guardrails cannot be forgotten per-tool.
- The hard part is not any single control, it is ordering and
  defaults: kill switch and allowlist must beat approval, and unknown
  roles/tools must fail closed.
- Redaction has to run on outputs too — catalog metadata itself
  carried a contact email.

## Status / pending

Code-complete offline: 14 unit tests pass, demo shows each control.
Pending live GCP (needs programme credits / project): Agent Identity
with real IAM bindings instead of session-state roles, Model Armor
instead of the regex injection/PII screens, Agent Gateway mediation,
audit sink to Cloud Logging, and a live ADK run proving the callback
path end to end with a model proposing a denied call.
