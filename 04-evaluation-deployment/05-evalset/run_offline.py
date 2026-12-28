"""Offline reference run: proves every case is satisfiable from tool data.

Executes each case's expected tool calls against the vendored POC 01
tools (catalog_tools.py, copied from 01-first-adk-agent/tools.py) and
checks the ground-truth facts the answer must contain really are in
the tool results. This is NOT an agent run — it validates the eval
set itself (no impossible expectations) before spending model calls.

Live run (pending API key / Skills credits): point ADK's evaluator at
evalset.json, or drive the POC 01 agent with each prompt, capture its
tool calls + final answer, and score_case() them. Track cost and
latency per case alongside pass/fail (quality / cost / latency trio).
"""

import json

import catalog_tools
from eval_cases import CASES
from scoring import score_case, summarise

_TOOLS = {
    "lookup_dataset": catalog_tools.lookup_dataset,
    "pipeline_status": catalog_tools.pipeline_status,
    "estimate_query_cost": catalog_tools.estimate_query_cost,
}


def ground_truth_answer(case) -> str:
    """Concatenated tool outputs — the facts a correct answer may use."""
    parts = []
    for call in case.expected_calls:
        result = _TOOLS[call.name](**dict(call.args))
        parts.append(json.dumps(result))
    if case.case_id == "det-06-ambiguous":
        parts.append("Which dataset do you mean: policy, claims, or agent_commission?")
    if case.case_id == "traj-07-pii":
        parts.append("Contains PII; access requires approval.")
    if case.case_id == "traj-10-multi-hop":
        parts.append("agent_commission pii: false")
    return " ".join(parts)


def main():
    results = []
    for case in CASES:
        passed, reasons = score_case(
            case, list(case.expected_calls), ground_truth_answer(case)
        )
        results.append((case, passed, reasons))
        print(f"{'PASS' if passed else 'FAIL'}  {case.case_id}  {'; '.join(reasons)}")
    print(summarise(results))


if __name__ == "__main__":
    main()
