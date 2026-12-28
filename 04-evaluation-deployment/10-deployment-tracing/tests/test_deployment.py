import json, os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from decision import canary_decision, health, monthly_cost, recommend, score
from tracing import Tracer
HERE = os.path.join(os.path.dirname(__file__), "..")

class TestTracing(unittest.TestCase):
    def test_nested_spans_share_trace(self):
        t = Tracer()
        with t.span("turn"):
            with t.span("llm", tokens=10, cost_usd=0.01):
                pass
        self.assertEqual(len({s.trace_id for s in t.spans}), 1)
        self.assertEqual(t.spans[0].parent, "turn")
    def test_summary_aggregates_cost(self):
        t = Tracer()
        with t.span("llm", tokens=100, cost_usd=0.02): pass
        with t.span("llm", tokens=50, cost_usd=0.01): pass
        agg = t.summary()["llm"]
        self.assertEqual(agg["count"], 2); self.assertEqual(agg["tokens"], 150)
        self.assertAlmostEqual(agg["cost_usd"], 0.03)
    def test_duration_recorded(self):
        t = Tracer()
        with t.span("x"): pass
        self.assertIsNotNone(t.spans[0].duration_ms)

class TestDecision(unittest.TestCase):
    def test_managed_memory_recommends_runtime(self):
        self.assertEqual(recommend(True), "agent_runtime")
    def test_stateless_recommends_cloud_run(self):
        self.assertEqual(recommend(False), "cloud_run")
    def test_scores_positive(self):
        self.assertGreater(score("agent_runtime"), 0)
    def test_cost_scales_with_requests(self):
        self.assertGreater(monthly_cost("cloud_run", 100000),
                           monthly_cost("cloud_run", 1000))
    def test_canary_promote_hold_rollback(self):
        self.assertEqual(canary_decision(0.001, 800, 800), "promote")
        self.assertEqual(canary_decision(0.001, 2000, 800), "hold")
        self.assertEqual(canary_decision(0.05, 800, 800), "rollback")
    def test_health(self):
        self.assertTrue(health(True)["ready"])
        self.assertFalse(health(False)["ready"])

class TestConfigs(unittest.TestCase):
    def test_agent_runtime_config_valid(self):
        cfg = json.load(open(os.path.join(HERE, "agent-runtime.json")))
        self.assertEqual(cfg["framework"], "adk")
        self.assertIn("google-adk==2.17.1", cfg["requirements"])
    def test_cloudrun_yaml_has_health_probe(self):
        text = open(os.path.join(HERE, "cloudrun.yaml")).read()
        self.assertIn("/health", text); self.assertIn("maxScale", text)
    def test_dockerfile_nonroot_and_port(self):
        text = open(os.path.join(HERE, "Dockerfile")).read()
        self.assertIn("USER nobody", text); self.assertIn("8080", text)

if __name__ == "__main__":
    unittest.main()
