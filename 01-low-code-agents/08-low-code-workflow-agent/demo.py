"""Demo: three intents, one approval denial, one fallback."""
import os
from compiler import LowCodeAgent, load_config

agent = LowCodeAgent(load_config(os.path.join(os.path.dirname(__file__), "agent.json")))
for q in ["who owns the dataset claims", "pipeline status of claims_load",
          "pipeline status of policy_load", "how much scan cost for policy",
          "book me a flight"]:
    print(f"Q: {q}\nA: {agent.run(q)}\n")
denied = LowCodeAgent(agent.config, approve=lambda tool, args: False)
print("Approval denied case:", denied.run("how much scan cost for claims"))
