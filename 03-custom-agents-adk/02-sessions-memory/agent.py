"""Sessions + memory POC: an assistant that remembers your preferences.

Exam domain: Developing custom agents (~33%).
Concepts demonstrated:
- Session state via ToolContext: tools read/write ``tool_context.state``
- ``user:`` state prefix: preferences persist across sessions for one user
- Long-term memory: PreloadMemoryTool loads relevant past-session memories
  into the prompt automatically; run_demo.py saves a finished session into
  the memory service with ``add_session_to_memory``
- Guardrails: only an allowlist of preferences can be stored, so the model
  cannot quietly persist arbitrary personal data

Two different things are both called "memory" in ADK, and the exam tests
the distinction:
- State = structured key/value data the app controls (this file's tools)
- Memory service = searchable recollection of past conversations
  (InMemoryMemoryService here; Memory Bank in production on Agent Runtime)

Run it (needs a Gemini API key or Google Cloud project):
    pip install -r requirements.txt
    export GOOGLE_API_KEY=...
    python run_demo.py     # scripted two-session demo
    adk web                # browser UI (state visible in the session panel)
"""

from google.adk.agents import LlmAgent
from google.adk.tools import ToolContext
from google.adk.tools.preload_memory_tool import PreloadMemoryTool

from preferences import forget_preference, recall_preferences, remember_preference


def set_preference(key: str, value: str, tool_context: ToolContext) -> dict:
    """Save a user preference so it is remembered in future sessions.

    Args:
        key: One of preferred_cloud, answer_style, cost_currency.
        value: The value to store, e.g. azure, brief, inr.
    """
    return remember_preference(tool_context.state, key, value)


def get_preferences(tool_context: ToolContext) -> dict:
    """Return the preferences remembered for this user."""
    return {"preferences": recall_preferences(tool_context.state)}


def clear_preference(key: str, tool_context: ToolContext) -> dict:
    """Forget one previously saved user preference."""
    return forget_preference(tool_context.state, key)


root_agent = LlmAgent(
    name="preference_aware_assistant",
    model="gemini-2.5-flash",
    description="Data-platform assistant that remembers user preferences across sessions.",
    instruction=(
        "You are a data-platform assistant. When the user states a "
        "preference about cloud platform, answer style, or cost currency, "
        "save it with set_preference and confirm what you saved. "
        "Use remembered preferences and any preloaded memories to tailor "
        "answers: prefer the user's cloud in examples, match their answer "
        "style, and quote costs in their currency. "
        "Never claim to remember something that is not in the saved "
        "preferences or preloaded memory."
    ),
    tools=[set_preference, get_preferences, clear_preference, PreloadMemoryTool()],
)
