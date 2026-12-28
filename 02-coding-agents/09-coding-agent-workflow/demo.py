"""Demo: watch the loop fail, fix, and pass the review gate."""
from coding_loop import run_loop
result = run_loop()
print("Plan:", " -> ".join(result["plan"]))
for h in result["history"]:
    print(f"Iteration {h['iteration']}: tests_pass={h['tests_pass']} gate={h['gate']}")
print("Shipped:", result["shipped"], "| scaffolded in", result["workdir"])
