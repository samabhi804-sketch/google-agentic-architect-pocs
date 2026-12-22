# 02 — Sessions + Memory

An assistant that remembers your preferences across sessions.

**Exam domain:** Developing custom agents (~33%). Also maps to the
"Manage Agent Memory and State" skill badge.

## The distinction this POC teaches

ADK has two different things both called "memory":

| | Session state | Memory service |
|---|---|---|
| What | Structured key/value data the app controls | Searchable recollection of past conversations |
| Written by | Tools via `tool_context.state` | `add_session_to_memory(session)` |
| Read by | State prefixes (`user:`, `app:`, `temp:`) | `PreloadMemoryTool` / `load_memory` |
| Here | `InMemorySessionService` | `InMemoryMemoryService` |
| Production | Database / Agent Runtime sessions | Memory Bank on Agent Runtime |

State prefixes: `user:` persists across sessions for one user, `app:` is
shared by all users, `temp:` never persists, no prefix is session-only.

## What it does

- `set_preference` / `get_preferences` / `clear_preference` tools, backed
  by an allowlist (`preferred_cloud`, `answer_style`, `cost_currency`) so
  the model cannot persist arbitrary personal data
- `PreloadMemoryTool` so relevant past sessions are loaded automatically
- `run_demo.py`: session 1 states preferences, the session is saved to
  memory, session 2 (brand new) still knows them

## Status

Code-complete. 7 unit tests pass, including one proving `user:` state
survives into a second session for the same user (and is invisible to a
different user) — no model needed for that check. Not yet run against a
live model; needs a Gemini API key or programme Skills credits.

## Run

```bash
pip install -r requirements.txt
export GOOGLE_API_KEY=...
python run_demo.py
# or: adk web
```
