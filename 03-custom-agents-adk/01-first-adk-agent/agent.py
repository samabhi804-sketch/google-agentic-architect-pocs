"""First ADK agent: a data-platform assistant.

Exam domain: Developing custom agents (~33%).
Concepts demonstrated:
- LlmAgent with a focused instruction (role, scope, guardrails)
- Function tools: plain Python functions ADK exposes to the model
- Model choice: a small/fast Gemini model is enough for tool routing;
  a larger model would be justified for complex reasoning, not lookup

Run it (needs a Gemini API key or Google Cloud project):
    pip install -r requirements.txt
    export GOOGLE_API_KEY=...        # from Google AI Studio
    adk run .                        # CLI chat
    adk web                          # browser UI

Try asking:
    "What is the claims dataset and who owns it?"
    "Is the agent_commission pipeline within its freshness SLA?"
    "Roughly what would scanning 50 million rows cost?"
"""

from google.adk.agents import LlmAgent

from tools import estimate_query_cost, lookup_dataset, pipeline_status

root_agent = LlmAgent(
    name="data_platform_assistant",
    model="gemini-2.5-flash",
    description="Answers questions about insurance datasets, pipeline freshness, and query cost.",
    instruction=(
        "You are a data-platform assistant for an insurance data team. "
        "Answer questions about datasets, ingestion pipeline status, and "
        "query cost using the tools provided — never invent catalog "
        "metadata, pipeline status, or prices. "
        "If a dataset contains PII, mention that access requires approval. "
        "If a pipeline is outside its freshness SLA, say so plainly and "
        "state how late it is. Keep answers short and factual."
    ),
    tools=[lookup_dataset, pipeline_status, estimate_query_cost],
)
