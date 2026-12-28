"""Offline demo: routing + context budget, no model needed."""
from pathlib import Path

from skill_registry import SkillRegistry

QUERIES = [
    "claims pipeline failed and the gold table is stale, SLA breached",
    "why is our Snowflake bill so high, credits burning every month?",
    "can I rename a column and change its data type in the silver table?",
    "write a haiku about monsoon rain in Pune",
]

if __name__ == "__main__":
    reg = SkillRegistry(Path(__file__).parent / "skills")
    print("Level 1 catalog (always in prompt):")
    print(reg.level1_catalog(), "\n")
    for q in QUERIES:
        skill, score = reg.route(q)
        name = skill.name if skill else "NO MATCH (answer directly)"
        b = reg.budget(skill.name if skill else None)
        print(f"{q!r}\n  -> {name} (score {score:.2f}) | prompt tokens "
              f"{b['with_disclosure']} vs {b['load_everything']} load-everything "
              f"(saved {b['saved_pct']}%)")
