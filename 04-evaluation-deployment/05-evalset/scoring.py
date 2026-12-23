"""Offline scoring for the 12-case eval set.

score_case(case, actual_calls, answer) -> (passed, reasons)

- Deterministic cases: exact tool-call sequence (name + arguments)
  and must/must-not-contain answer facts.
- Trajectory cases: same trajectory check, plus rubric approximated
  by the case's must_contain facts. Live, replace/augment with an
  LLM judge scoring case.rubric 0/1 (see evalset.json rubrics and
  README). Keeping the offline approximation means CI catches
  trajectory regressions without a model or API key.

Numbers in answers are normalised (commas / $ stripped) so
"182,340 rows" matches must_contain "182340".
"""

import re

from eval_cases import ToolCall


def _normalise(text: str) -> str:
    return re.sub(r"[,$]", "", text.lower())


def score_case(case, actual_calls, answer: str):
    """actual_calls: list[ToolCall] in the order the agent made them."""
    reasons = []
    expected = list(case.expected_calls)
    actual = list(actual_calls)
    if actual != expected:
        reasons.append(f"tool trajectory {actual} != expected {expected}")
    normalised = _normalise(answer)
    for needle in case.must_contain:
        if _normalise(needle) not in normalised:
            reasons.append(f"answer missing required fact: {needle!r}")
    for needle in case.must_not_contain:
        if _normalise(needle) in normalised:
            reasons.append(f"answer contains forbidden fact: {needle!r}")
    return (not reasons), reasons


def summarise(results):
    """results: list of (case, passed, reasons). Deterministic must be 6/6."""
    det = [r for r in results if r[0].kind == "deterministic"]
    traj = [r for r in results if r[0].kind == "trajectory"]
    return {
        "deterministic": f"{sum(p for _, p, _ in det)}/{len(det)}",
        "trajectory": f"{sum(p for _, p, _ in traj)}/{len(traj)}",
        "all_passed": all(p for _, p, _ in results),
    }
