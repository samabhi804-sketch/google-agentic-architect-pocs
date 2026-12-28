"""Compile a declarative low-code agent config into a runnable agent.

Simulates what Gemini Enterprise / Workflow Builder does behind the canvas:
validate the config, bind tools by name, route intent -> tool -> condition
-> response, and enforce the guardrails declared in the config. No model
call: intent matching is phrase overlap, standing in for the builder's NLU.
"""
import json
from tools import TOOLS

REQUIRED = ("name", "description", "intents", "guardrails", "fallback_response")

class ConfigError(ValueError):
    pass

def validate(config):
    errors = []
    for field in REQUIRED:
        if field not in config:
            errors.append(f"missing field: {field}")
    guard = config.get("guardrails", {})
    allowed = set(guard.get("allowed_tools", []))
    if not allowed:
        errors.append("guardrails.allowed_tools must not be empty")
    if guard.get("max_steps", 0) < 1:
        errors.append("guardrails.max_steps must be >= 1")
    for tool in guard.get("require_approval_tools", []):
        if tool not in allowed:
            errors.append(f"approval tool {tool} not in allowed_tools")
    seen = set()
    for intent in config.get("intents", []):
        name = intent.get("name", "?")
        if name in seen:
            errors.append(f"duplicate intent: {name}")
        seen.add(name)
        if not intent.get("phrases"):
            errors.append(f"intent {name}: phrases required")
        tool = intent.get("tool")
        if tool not in TOOLS:
            errors.append(f"intent {name}: unknown tool {tool}")
        elif tool not in allowed:
            errors.append(f"intent {name}: tool {tool} not allowlisted")
        if "response_template" not in intent and "condition" not in intent:
            errors.append(f"intent {name}: needs response_template or condition")
        cond = intent.get("condition")
        if cond and not {"field", "op", "value", "then", "else"} <= set(cond):
            errors.append(f"intent {name}: condition incomplete")
    if errors:
        raise ConfigError("; ".join(errors))
    return config

def load_config(path):
    with open(path) as fh:
        return validate(json.load(fh))

class LowCodeAgent:
    def __init__(self, config, approve=None):
        self.config = validate(config)
        self.approve = approve or (lambda tool, args: True)
        self.trace = []

    def _match(self, text):
        text = text.lower()
        best, score = None, 0
        for intent in self.config["intents"]:
            hits = sum(1 for p in intent["phrases"] if p in text)
            if hits > score:
                best, score = intent, hits
        return best

    def run(self, text):
        self.trace = []
        intent = self._match(text)
        if intent is None:
            return self.config["fallback_response"]
        guard = self.config["guardrails"]
        steps = 0
        args = {k: text.strip().split()[-1].strip("?.")
                for k, v in intent.get("args_from", {}).items() if v == "last_token"}
        tool = intent["tool"]
        if tool in guard.get("require_approval_tools", []):
            steps += 1
            if not self.approve(tool, args):
                self.trace.append({"step": "approval_denied", "tool": tool})
                return f"Approval denied for {tool}; nothing was run."
        steps += 1
        if steps > guard["max_steps"]:
            return "Step limit reached; stopping."
        result = TOOLS[tool](**args)
        self.trace.append({"step": "tool", "tool": tool, "args": args, "result": result})
        cond = intent.get("condition")
        if cond:
            hit = result.get(cond["field"]) == cond["value"] if cond["op"] == "eq" else False
            template = cond["then"] if hit else cond["else"]
        else:
            template = intent["response_template"]
        return template.format(**result)
