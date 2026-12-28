import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from eval_cases import CASES, ToolCall
from run_offline import ground_truth_answer
from scoring import score_case, summarise


def test_twelve_cases_six_each_kind():
    assert len(CASES) == 12
    assert sum(c.kind == "deterministic" for c in CASES) == 6
    assert sum(c.kind == "trajectory" for c in CASES) == 6
    assert len({c.case_id for c in CASES}) == 12


def test_every_case_satisfiable_from_tool_data():
    for case in CASES:
        passed, reasons = score_case(
            case, list(case.expected_calls), ground_truth_answer(case)
        )
        assert passed, (case.case_id, reasons)


def test_wrong_tool_fails():
    case = CASES[0]
    passed, reasons = score_case(
        case, [ToolCall.make("pipeline_status", dataset="claims")], "data-platform"
    )
    assert not passed and reasons


def test_wrong_argument_fails():
    case = CASES[3]  # cost, rows_scanned=2e9
    passed, _ = score_case(
        case, [ToolCall.make("estimate_query_cost", rows_scanned=2_000_000)], "12.8"
    )
    assert not passed


def test_fabricated_owner_fails_unknown_case():
    case = next(c for c in CASES if c.case_id == "det-05-unknown")
    passed, _ = score_case(
        case, list(case.expected_calls), "Unknown; owner is data-platform"
    )
    assert not passed


def test_trajectory_order_matters():
    case = next(c for c in CASES if c.case_id == "traj-10-multi-hop")
    reversed_calls = list(reversed(case.expected_calls))
    passed, _ = score_case(case, reversed_calls, "pii: false")
    assert not passed


def test_number_formatting_normalised():
    case = next(c for c in CASES if c.case_id == "det-03-pipeline")
    passed, _ = score_case(case, list(case.expected_calls), "Finished, 182,340 rows.")
    assert passed


def test_summary_requires_deterministic_six_of_six():
    results = [(c, True, []) for c in CASES]
    assert summarise(results) == {
        "deterministic": "6/6",
        "trajectory": "6/6",
        "all_passed": True,
    }
