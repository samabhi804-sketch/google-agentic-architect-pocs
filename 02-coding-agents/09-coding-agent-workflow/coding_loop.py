"""Coding-agent loop, offline and deterministic.

Simulates the Antigravity / Agents CLI loop: spec -> plan (task
decomposition) -> scaffold -> run tests -> review gate -> iterate on the
failing test. The "generator" is deterministic templates standing in for
the model; v1 deliberately misses the 404 case so the loop must iterate.
"""
import os, subprocess, sys, tempfile

PLAN = ["route table + JSON helpers", "GET /health", "GET /pipelines",
        "GET /pipelines/<name> with 404", "405 for non-GET", "tests"]

SERVICE_V1 = """
import json
PIPELINES = {"policy_load": "succeeded", "claims_load": "failed"}
def route(method, path):
    if method != "GET":
        return 405, {"error": "method not allowed"}
    if path == "/health":
        return 200, {"status": "ok"}
    if path == "/pipelines":
        return 200, {"pipelines": [{"name": n, "status": s} for n, s in PIPELINES.items()]}
    if path.startswith("/pipelines/"):
        name = path.split("/", 2)[2]
        return 200, {"name": name, "status": PIPELINES.get(name, "unknown")}
    return 404, {"error": "not found"}
"""
# Iteration 2: the fix the failing test forces (unknown pipeline -> 404).
FIX_OLD = 'return 200, {"name": name, "status": PIPELINES.get(name, "unknown")}'
FIX_NEW = ('if name not in PIPELINES:\n            return 404, {"error": "unknown pipeline"}\n'
           '        return 200, {"name": name, "status": PIPELINES[name]}')

TESTS = """
import unittest
from service import route
class TestService(unittest.TestCase):
    def test_health(self): self.assertEqual(route("GET", "/health"), (200, {"status": "ok"}))
    def test_list(self):
        code, body = route("GET", "/pipelines")
        self.assertEqual(code, 200); self.assertEqual(len(body["pipelines"]), 2)
    def test_one(self): self.assertEqual(route("GET", "/pipelines/policy_load")[1]["status"], "succeeded")
    def test_unknown_404(self): self.assertEqual(route("GET", "/pipelines/nope")[0], 404)
    def test_method_405(self): self.assertEqual(route("POST", "/health")[0], 405)
    def test_bad_path_404(self): self.assertEqual(route("GET", "/nope")[0], 404)
if __name__ == "__main__": unittest.main()
"""

def review_gate(files, test_output):
    """Diff review checklist a human (or reviewer agent) applies."""
    checks = {
        "tests_pass": "OK" in test_output and "FAILED" not in test_output,
        "no_secrets": not any(k in src for src in files.values()
                              for k in ("api_key", "password", "AKIA")),
        "stdlib_only": all("import requests" not in s and "import flask" not in s
                           for s in files.values()),
        "small_diff": sum(len(s.splitlines()) for s in files.values()) < 200,
    }
    return checks

def run_loop(workdir=None):
    workdir = workdir or tempfile.mkdtemp(prefix="coding-loop-")
    files = {"service.py": SERVICE_V1, "test_service.py": TESTS}
    history = []
    for iteration in (1, 2):
        for name, src in files.items():
            with open(os.path.join(workdir, name), "w") as fh:
                fh.write(src)
        proc = subprocess.run([sys.executable, "-m", "unittest", "test_service"],
                              cwd=workdir, capture_output=True, text=True)
        output = proc.stderr + proc.stdout
        gate = review_gate(files, output)
        history.append({"iteration": iteration, "tests_pass": gate["tests_pass"],
                        "gate": gate})
        if gate["tests_pass"]:
            break
        # Iterate: apply the targeted fix, per AGENTS.md fix code not tests.
        files["service.py"] = files["service.py"].replace(FIX_OLD, FIX_NEW)
    return {"plan": PLAN, "history": history, "files": files, "workdir": workdir,
            "shipped": history[-1]["tests_pass"] and all(history[-1]["gate"].values())}
