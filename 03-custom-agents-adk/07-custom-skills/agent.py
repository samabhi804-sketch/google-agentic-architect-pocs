"""ADK agent whose instruction carries only Level 1 skill metadata.

The model sees the catalog (name + trigger description per skill) and a
load_skill tool; it pulls a skill body (Level 2) only when a request
matches, and references (Level 3) only when the body points to them.
That is the whole point of custom skills: expertise on tap, not in prompt.

Run it (needs a Gemini API key or Google Cloud project):
    pip install -r requirements.txt
    export GOOGLE_API_KEY=...
    adk run .   /   adk web

Try: "claims pipeline failed again, gold table is stale"
     "why is our Snowflake bill doubling every month?"
     "can I rename customer_id to cust_id in the silver table?"
"""
from pathlib import Path

from google.adk.agents import LlmAgent

from skill_registry import SkillRegistry

REGISTRY = SkillRegistry(Path(__file__).parent / "skills")
MODEL = "gemini-2.5-flash"


def load_skill(name: str) -> dict:
    """Load the full workflow for a skill from the catalog.

    Args:
        name: Skill name exactly as listed in the catalog.
    """
    return {"skill": name, "workflow": REGISTRY.load_skill(name)}


def load_reference(skill_name: str, filename: str) -> dict:
    """Load a reference file a skill body points to.

    Args:
        skill_name: Skill that owns the reference.
        filename: Reference file name, e.g. severity-matrix.md.
    """
    return {"skill": skill_name,
            "reference": REGISTRY.load_reference(skill_name, filename)}


def build_agent() -> LlmAgent:
    instruction = (
        "You are a data architecture assistant. You have custom skills; "
        "their catalog is below. When a request matches a skill's trigger "
        "description, call load_skill first and follow that workflow, "
        "guardrails and output format exactly. Load a reference only when "
        "the skill body tells you to. If nothing matches, answer directly "
        "and say no skill applied.\n\nSkill catalog:\n"
        + REGISTRY.level1_catalog()
    )
    return LlmAgent(name="data_architect_skills_agent", model=MODEL,
                    description="Data architect agent with on-demand custom skills.",
                    instruction=instruction, tools=[load_skill, load_reference])


root_agent = build_agent()
