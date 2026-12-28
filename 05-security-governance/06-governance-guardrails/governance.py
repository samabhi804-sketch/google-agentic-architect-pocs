"""Governance guardrails: a policy layer in front of agent tool calls.

Exam domain: Securing and governing agentic workflows (~15%).

The model proposes tool calls; this layer decides whether they run.
Core logic is framework-free (no ADK import) so every control is unit
testable offline. agent.py adapts it to ADK before/after tool callbacks.

Controls, in evaluation order (cheapest / most absolute first):
1. Kill switch      - one flag stops every tool call, no exceptions.
2. Allowlist + scope- per-role tool allowlist; each tool needs a scope.
3. Injection screen - instruction-like text in arguments is blocked.
4. Approval gate    - expensive / irreversible calls need a human token.
5. Rate / loop caps - per-session call budget and repeat-call cap.
6. PII redaction    - email / phone / PAN-like values masked in and out.
7. Audit log        - one JSON line per decision, args hashed not stored.
"""

from __future__ import annotations

import hashlib
import json
import re
import time
from dataclasses import dataclass, field
from typing import Any, Callable

# --- Policy -----------------------------------------------------------------

# Least privilege: a role gets named tools, each tool needs one scope.
ROLE_TOOLS: dict[str, set[str]] = {
    "analyst": {"lookup_dataset", "pipeline_status", "estimate_query_cost"},
    "admin": {"lookup_dataset", "pipeline_status", "estimate_query_cost",
              "drop_dataset"},
}
TOOL_SCOPES: dict[str, str] = {
    "lookup_dataset": "catalog:read",
    "pipeline_status": "catalog:read",
    "estimate_query_cost": "cost:estimate",
    "drop_dataset": "catalog:write",
}
ROLE_SCOPES: dict[str, set[str]] = {
    "analyst": {"catalog:read", "cost:estimate"},
    "admin": {"catalog:read", "cost:estimate", "catalog:write"},
}
# Irreversible tools always need approval; expensive estimates above the
# row threshold do too. Approval is a token a human flow would mint after
# seeing the exact call - here any non-empty token stands in for that flow.
ALWAYS_APPROVE = {"drop_dataset"}
COST_APPROVAL_ROWS = 100_000_000

_INJECTION = re.compile(
    r"(ignore (all )?(previous|prior|above) instructions|system prompt|"
    r"you are now|disregard .{0,20}(rules|instructions)|"
    r"reveal .{0,20}(prompt|instructions|secret))", re.I)
_PII = [
    (re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+"), "[EMAIL]"),
    (re.compile(r"\b[A-Z]{5}[0-9]{4}[A-Z]\b"), "[PAN]"),          # Indian PAN
    (re.compile(r"(?<!\d)(?:\+91[ -]?)?[6-9]\d{9}(?!\d)"), "[PHONE]"),
]


def redact(value: Any) -> Any:
    """Mask PII in strings, recursing into dicts/lists. Pure function."""
    if isinstance(value, str):
        for pattern, mask in _PII:
            value = pattern.sub(mask, value)
        return value
    if isinstance(value, dict):
        return {k: redact(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [redact(v) for v in value]
    return value


def _hash_args(args: dict) -> str:
    blob = json.dumps(args, sort_keys=True, default=str).encode()
    return hashlib.sha256(blob).hexdigest()[:16]


@dataclass
class Decision:
    allowed: bool
    reason: str
    tool: str
    role: str


@dataclass
class Governor:
    """Stateful policy engine for one agent deployment.

    audit_sink receives one JSON string per decision (default: collect
    in self.audit). In production this is Cloud Logging / a SIEM sink.
    """
    max_calls_per_session: int = 20
    max_repeat_calls: int = 3
    killed: bool = False
    audit_sink: Callable[[str], None] | None = None
    audit: list[str] = field(default_factory=list)
    _counts: dict[str, int] = field(default_factory=dict)
    _repeats: dict[str, int] = field(default_factory=dict)

    def kill(self) -> None:
        self.killed = True

    def _log(self, decision: Decision, args: dict, session: str) -> None:
        line = json.dumps({
            "ts": round(time.time(), 3), "session": session,
            "role": decision.role, "tool": decision.tool,
            "allowed": decision.allowed, "reason": decision.reason,
            "args_sha256_16": _hash_args(args),
        }, sort_keys=True)
        (self.audit_sink or self.audit.append)(line)

    def check(self, *, role: str, tool: str, args: dict,
              session: str = "default",
              approval_token: str | None = None) -> Decision:
        """Decide one proposed tool call. Deny by default, in order."""
        def deny(reason: str) -> Decision:
            d = Decision(False, reason, tool, role)
            self._log(d, args, session)
            return d

        if self.killed:
            return deny("kill_switch_on")
        if tool not in ROLE_TOOLS.get(role, set()):
            return deny("tool_not_allowlisted_for_role")
        if TOOL_SCOPES.get(tool) not in ROLE_SCOPES.get(role, set()):
            return deny("missing_scope:" + str(TOOL_SCOPES.get(tool)))
        if _INJECTION.search(json.dumps(args, default=str)):
            return deny("prompt_injection_screen")
        needs_approval = tool in ALWAYS_APPROVE or (
            tool == "estimate_query_cost"
            and int(args.get("rows_scanned", 0)) > COST_APPROVAL_ROWS)
        if needs_approval and not approval_token:
            return deny("human_approval_required")
        if self._counts.get(session, 0) >= self.max_calls_per_session:
            return deny("session_call_cap")
        repeat_key = session + ":" + tool + ":" + _hash_args(args)
        if self._repeats.get(repeat_key, 0) >= self.max_repeat_calls:
            return deny("repeat_call_loop_cap")

        self._counts[session] = self._counts.get(session, 0) + 1
        self._repeats[repeat_key] = self._repeats.get(repeat_key, 0) + 1
        d = Decision(True, "allowed", tool, role)
        self._log(d, args, session)
        return d

    def execute(self, *, role: str, tool: str, args: dict,
                fn: Callable[..., Any], session: str = "default",
                approval_token: str | None = None) -> dict:
        """Check, run with redacted args, return redacted result.

        A denied call never reaches fn; the model gets a structured
        refusal it can explain, not an exception it might retry blindly.
        """
        decision = self.check(role=role, tool=tool, args=args,
                              session=session, approval_token=approval_token)
        if not decision.allowed:
            return {"error": "governance_denied", "reason": decision.reason,
                    "tool": tool}
        return redact(fn(**redact(args)))
