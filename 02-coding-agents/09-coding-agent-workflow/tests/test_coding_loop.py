import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from coding_loop import PLAN, SERVICE_V1, review_gate, run_loop

class TestCodingLoop(unittest.TestCase):
    @classmethod
    def setUpClass(cls): cls.result = run_loop()
    def test_plan_covers_spec(self):
        self.assertTrue(any("404" in t for t in PLAN))
        self.assertTrue(any("405" in t for t in PLAN))
    def test_first_iteration_fails(self):
        self.assertFalse(self.result["history"][0]["tests_pass"])
    def test_loop_iterates_and_ships(self):
        self.assertTrue(self.result["shipped"])
        self.assertEqual(len(self.result["history"]), 2)
    def test_fix_applied_to_code_not_tests(self):
        self.assertIn("unknown pipeline", self.result["files"]["service.py"])
    def test_scaffolded_files_exist(self):
        for name in ("service.py", "test_service.py"):
            self.assertTrue(os.path.exists(os.path.join(self.result["workdir"], name)))
    def test_review_gate_catches_secret(self):
        gate = review_gate({"x.py": "api_key = 'sk-123'"}, "OK")
        self.assertFalse(gate["no_secrets"])
    def test_review_gate_catches_dependency(self):
        gate = review_gate({"x.py": "import flask"}, "OK")
        self.assertFalse(gate["stdlib_only"])
    def test_review_gate_requires_passing_tests(self):
        self.assertFalse(review_gate({"x.py": ""}, "FAILED")["tests_pass"])
    def test_v1_is_the_buggy_version(self):
        self.assertIn("unknown", SERVICE_V1)
    def test_agents_md_present(self):
        path = os.path.join(os.path.dirname(__file__), "..", "AGENTS.md")
        self.assertIn("spec.md", open(path).read())

if __name__ == "__main__":
    unittest.main()
