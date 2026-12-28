import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent))
from skill_registry import Skill, SkillRegistry, parse_skill_md, validate

SKILLS = Path(__file__).parent.parent / "skills"


@pytest.fixture(scope="module")
def reg():
    return SkillRegistry(SKILLS)


def test_discovers_three_skills(reg):
    assert set(reg.skills) == {"pipeline-incident-triage",
                               "cost-optimisation-review", "schema-change-review"}


def test_all_skills_valid(reg):
    assert all(validate(s) == [] for s in reg.skills.values())


def test_validation_catches_missing_name():
    s = Skill(name="", description="x" * 60 + " use when testing", body="y" * 300, path=Path("."))
    assert any("name" in e for e in validate(s))


def test_validation_catches_thin_description():
    s = Skill(name="ok-name", description="short", body="y" * 300, path=Path("."))
    assert any("description" in e for e in validate(s))


def test_validation_requires_trigger_phrase():
    s = Skill(name="ok-name", description="d" * 80, body="y" * 300, path=Path("."))
    assert any("trigger" in e for e in validate(s))


def test_parse_rejects_missing_frontmatter():
    with pytest.raises(ValueError):
        parse_skill_md("# no frontmatter", Path("SKILL.md"))


@pytest.mark.parametrize("query,expected", [
    ("pipeline failed, data is stale and SLA breached", "pipeline-incident-triage"),
    ("Snowflake bill high, credits burning, cut cost", "cost-optimisation-review"),
    ("rename column, change data type, break downstream?", "schema-change-review"),
])
def test_routing(reg, query, expected):
    skill, score = reg.route(query)
    assert skill is not None and skill.name == expected and score >= 0.35


def test_no_match_fallback(reg):
    skill, _ = reg.route("write a haiku about monsoon rain")
    assert skill is None


def test_level1_is_metadata_only(reg):
    catalog = reg.level1_catalog()
    assert "pipeline-incident-triage" in catalog
    assert "Guardrails" not in catalog  # bodies stay out of the prompt


def test_load_skill_returns_body(reg):
    body = reg.load_skill("pipeline-incident-triage")
    assert "Workflow" in body and "Guardrails" in body
    assert "Unknown skill" in reg.load_skill("nope")


def test_level3_reference_loading(reg):
    ref = reg.load_reference("pipeline-incident-triage", "severity-matrix.md")
    assert "S1" in ref
    assert "No reference" in reg.load_reference("pipeline-incident-triage", "nope.md")


def test_budget_saves_tokens(reg):
    b = reg.budget("cost-optimisation-review")
    assert b["with_disclosure"] < b["load_everything"]
    assert b["saved_tokens"] > 0 and 0 < b["saved_pct"] < 100
    assert reg.budget(None)["selected_body_tokens"] == 0


def test_skill_script_runs():
    script = SKILLS / "cost-optimisation-review/scripts/estimate_saving.py"
    out = subprocess.run([sys.executable, str(script), "4.20", "720", "40"],
                         capture_output=True, text=True, check=True)
    assert "1209.6" in out.stdout  # 4.20*720*40% monthly saving
