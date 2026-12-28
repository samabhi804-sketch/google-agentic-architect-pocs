import copy, json, os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from compiler import ConfigError, LowCodeAgent, load_config, validate

CFG = load_config(os.path.join(os.path.dirname(__file__), "..", "agent.json"))

class TestLowCode(unittest.TestCase):
    def test_valid_config_loads(self):
        self.assertEqual(CFG["name"], "data-platform-assistant-lowcode")
    def test_missing_field_rejected(self):
        bad = copy.deepcopy(CFG); del bad["intents"]
        with self.assertRaises(ConfigError): validate(bad)
    def test_unknown_tool_rejected(self):
        bad = copy.deepcopy(CFG); bad["intents"][0]["tool"] = "drop_table"
        with self.assertRaises(ConfigError): validate(bad)
    def test_non_allowlisted_tool_rejected(self):
        bad = copy.deepcopy(CFG)
        bad["guardrails"]["allowed_tools"].remove("lookup_dataset")
        with self.assertRaises(ConfigError): validate(bad)
    def test_duplicate_intent_rejected(self):
        bad = copy.deepcopy(CFG); bad["intents"][1]["name"] = bad["intents"][0]["name"]
        with self.assertRaises(ConfigError): validate(bad)
    def test_dataset_intent(self):
        out = LowCodeAgent(CFG).run("who owns the dataset claims")
        self.assertIn("claims-data", out)
    def test_condition_then_branch_alerts(self):
        out = LowCodeAgent(CFG).run("pipeline status of claims_load")
        self.assertTrue(out.startswith("ALERT"))
    def test_condition_else_branch(self):
        out = LowCodeAgent(CFG).run("pipeline status of policy_load")
        self.assertIn("succeeded", out)
    def test_approval_gate_blocks_cost_tool(self):
        agent = LowCodeAgent(CFG, approve=lambda t, a: False)
        self.assertIn("Approval denied", agent.run("how much scan cost for claims"))
    def test_approval_granted_runs(self):
        out = LowCodeAgent(CFG).run("how much scan cost for claims")
        self.assertIn("credits", out)
    def test_fallback_for_unmatched(self):
        self.assertIn("dataset lookup", LowCodeAgent(CFG).run("book me a flight"))
    def test_trace_records_tool_call(self):
        agent = LowCodeAgent(CFG); agent.run("who owns the dataset policy")
        self.assertEqual(agent.trace[-1]["tool"], "lookup_dataset")

if __name__ == "__main__":
    unittest.main()
