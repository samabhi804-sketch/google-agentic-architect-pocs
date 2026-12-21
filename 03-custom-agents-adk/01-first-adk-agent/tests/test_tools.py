"""Unit tests for the agent's tools — no model or API key needed.

Run:  python -m unittest discover -s tests
"""

import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from tools import estimate_query_cost, lookup_dataset, pipeline_status


class TestLookupDataset(unittest.TestCase):
    def test_known_dataset(self):
        result = lookup_dataset("claims")
        self.assertEqual(result["table"], "insurance.claims")
        self.assertTrue(result["pii"])

    def test_case_insensitive(self):
        self.assertEqual(lookup_dataset(" Policy ")["table"], "insurance.policy")

    def test_unknown_dataset_lists_options(self):
        result = lookup_dataset("nope")
        self.assertIn("error", result)
        self.assertIn("claims", result["available"])


class TestPipelineStatus(unittest.TestCase):
    def test_within_sla(self):
        result = pipeline_status("policy")
        self.assertTrue(result["within_sla"])

    def test_failed_pipeline_outside_sla(self):
        result = pipeline_status("agent_commission")
        self.assertEqual(result["status"], "failed")
        self.assertFalse(result["within_sla"])

    def test_unknown_dataset(self):
        self.assertIn("error", pipeline_status("nope"))


class TestEstimateQueryCost(unittest.TestCase):
    def test_cost_scales_with_rows(self):
        small = estimate_query_cost(1_000_000)["cost_usd_approx"]
        large = estimate_query_cost(50_000_000)["cost_usd_approx"]
        self.assertGreater(large, small)

    def test_negative_rows_rejected(self):
        self.assertIn("error", estimate_query_cost(-5))


if __name__ == "__main__":
    unittest.main()
