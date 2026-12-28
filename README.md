# Google Cloud Professional Agentic Architect — POC Projects

Proof-of-concept projects built while preparing for the Google Cloud
Professional Agentic Architect certification (Hack2skill Agentic Architect
Accelerator India, Fast Track).

Background: Data Architect (Azure, Databricks, Snowflake) moving into
agentic architecture on Google Cloud. Each POC maps to an exam domain and
ends with something runnable, evaluated, or deployed — not just notes.

## Structure

| Folder | Exam domain | Weight |
|---|---|---|
| `01-low-code-agents/` | Building agents using low-code tools | ~13% |
| `02-coding-agents/` | Using coding agents for application development | ~17% |
| `03-custom-agents-adk/` | Developing custom agents (ADK) | ~33% |
| `04-evaluation-deployment/` | Evaluating and deploying agentic workflows | ~22% |
| `05-security-governance/` | Securing and governing agentic workflows | ~15% |
| `notes/` | Study notes, Azure → Google Cloud mappings, exam-guide summaries | — |

## Planned POCs

- [x] Low-code agent: declarative Workflow Builder style config compiled to a runnable agent, limits vs ADK (`01-low-code-agents/08-low-code-workflow-agent/`; simulated builder, live Gemini Enterprise pending programme credits)
- [x] Coding-agent workflow: spec -> plan -> scaffold -> tests -> review gate -> iterate, shipping a stdlib pipeline-status API (`02-coding-agents/09-coding-agent-workflow/`; deterministic offline loop, Antigravity / Agents CLI live run pending programme credits)
- [x] First ADK agent: data-platform assistant with catalog, pipeline-status, and query-cost tools (`03-custom-agents-adk/01-first-adk-agent/`)
- [x] RAG agent over architecture documents (`03-custom-agents-adk/03-rag-agent/`; local TF-IDF index, Agent Search / Vector Search swap-in pending programme credits)
- [x] Multi-agent system: coordinator + RAG sub-agent + tool sub-agent (`03-custom-agents-adk/04-multi-agent-coordinator/`; both `sub_agents` transfer and `AgentTool` patterns, MCP tools and A2A exposure pending capstone)
- [x] Sessions and memory: agent that remembers user preferences across sessions (`03-custom-agents-adk/02-sessions-memory/`; in-memory services, Memory Bank swap-in pending programme credits)
- [x] Evaluation: 12-case evalset for POC 01, deterministic + trajectory/rubric (`04-evaluation-deployment/05-evalset/`; offline scorer + ADK EvalSet JSON, live judged run pending API key/credits)
- [x] Deployment: Agent Runtime vs Cloud Run scored decision + cost model, OTel-style tracing, canary/rollback gate (`04-evaluation-deployment/10-deployment-tracing/`; live deploy + Cloud Trace export pending programme credits)
- [x] Governance: guardrail layer for tool calls — role allowlist/scopes, human approval, PII redaction, injection screen, caps, audit log, kill switch (`05-security-governance/06-governance-guardrails/`; Agent Identity / Model Armor / Agent Gateway swap-in pending programme credits)
- [x] Custom skills: SKILL.md playbooks with progressive disclosure — Level 1 catalog in prompt, body/reference/script loaded on demand (`03-custom-agents-adk/07-custom-skills/`; live model run pending API key/credits)

## Capstone

A governed data-architecture assistant: coordinator ADK agent delegating to a
RAG sub-agent over architecture documents and a tool sub-agent querying
BigQuery, with Memory Bank, MCP tool connections, an evalset, read-only
Agent Identity, and full tracing.

## Conventions

- One folder per POC with its own README: problem, architecture, how to run, what I learned
- Python 3.10+, virtual environment per POC, dependencies pinned in `requirements.txt`
- No credentials in the repo — environment variables and Application Default Credentials only
- Changes land via pull request: one branch per POC (`poc/03-rag-agent`), PR describes what was built, what was tested, and what is still pending; merge after checks pass
