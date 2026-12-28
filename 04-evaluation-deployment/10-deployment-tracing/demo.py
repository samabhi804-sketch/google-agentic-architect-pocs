"""Demo: traced agent turn + platform recommendation + canary gate."""
from decision import canary_decision, monthly_cost, recommend, score
from tracing import Tracer

tracer = Tracer()
with tracer.span("agent.turn", user="demo") as turn:
    with tracer.span("llm.call", tokens=850, cost_usd=0.0021):
        pass
    with tracer.span("tool.lookup_dataset", tokens=0, cost_usd=0.0):
        pass
    turn.attributes["tokens"] = 850
print("Trace summary:", tracer.summary())
print("Scores:", {p: score(p) for p in ("agent_runtime", "cloud_run")})
print("Recommend (managed memory):", recommend(True),
      "| stateless:", recommend(False))
for req in (1_000, 100_000):
    print(f"{req} req/mo: cloud_run=${monthly_cost('cloud_run', req)}",
          f"agent_runtime=${monthly_cost('agent_runtime', req)}")
print("Canary:", canary_decision(0.002, 900, 800),
      canary_decision(0.05, 900, 800), canary_decision(0.002, 2000, 800))
