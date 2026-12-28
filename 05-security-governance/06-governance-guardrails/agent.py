"""ADK wiring: Governor as before/after tool callbacks.

Verified against google-adk 2.17.1: before_tool_callback(tool, args,
tool_context) returning a dict skips the tool and uses the dict as the
tool response; returning None lets the call proceed. That is exactly a
policy gate. after_tool_callback can replace the response, which is
where output redaction hooks in.

Role comes from session state ("role", default analyst) - in production
that state is set from the authenticated identity (Agent Identity /
IAM), never from model output.
"""

from google.adk.agents import LlmAgent

from catalog_tools import (drop_dataset, estimate_query_cost,
                           lookup_dataset, pipeline_status)
from governance import Governor, redact

governor = Governor()


def before_tool(tool, args, tool_context):
    role = tool_context.state.get("role", "analyst")
    decision = governor.check(
        role=role, tool=tool.name, args=args,
        session=getattr(tool_context, "invocation_id", "default"),
        approval_token=tool_context.state.get("approval_token"))
    if decision.allowed:
        return None  # proceed with the real tool call
    return {"error": "governance_denied", "reason": decision.reason,
            "tool": tool.name}


def after_tool(tool, args, tool_context, tool_response):
    return redact(tool_response)


root_agent = LlmAgent(
    name="governed_data_platform_assistant",
    model="gemini-2.5-flash",
    description="POC 01 assistant behind governance guardrails.",
    instruction=(
        "Answer dataset, pipeline and cost questions with the tools. "
        "If a tool returns governance_denied, explain the reason plainly "
        "and do not retry the same call. Never invent catalog data."
    ),
    tools=[lookup_dataset, pipeline_status, estimate_query_cost,
           drop_dataset],
    before_tool_callback=before_tool,
    after_tool_callback=after_tool,
)
