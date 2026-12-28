"""Custom skills registry: progressive disclosure for agent playbooks.

A skill is a folder with SKILL.md (YAML frontmatter + workflow body) and
optional references/ and scripts/. Loading every skill body into the system
prompt bloats context and dilutes attention, so disclosure is tiered:

- Level 1 (always in prompt): name + description metadata only.
- Level 2 (on match): the SKILL.md body, loaded via load_skill().
- Level 3 (on demand): references/*.md and scripts/* inside the skill.

The router is a deterministic TF-IDF mirror of what the model does with
Level 1 descriptions, so routing is unit-testable and doubles as eval
labels (see POC 05). Framework-free: no ADK import here.
"""
from __future__ import annotations

import math
import re
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path

STOP = set("the a an and or to of in is it for on with as at by from be this that user asks when use".split())
MIN_DESC, MAX_DESC = 40, 400


def tokens(text: str) -> list[str]:
    return [t for t in re.findall(r"[a-z0-9]+", text.lower()) if t not in STOP and len(t) > 2]


def estimate_tokens(text: str) -> int:
    """Rough prompt-token estimate (~4 chars/token), good enough for budgets."""
    return max(1, round(len(text) / 4))


@dataclass
class Skill:
    name: str
    description: str
    body: str
    path: Path
    references: list[Path] = field(default_factory=list)
    scripts: list[Path] = field(default_factory=list)

    @property
    def level1(self) -> str:
        return f"- {self.name}: {self.description}"

    @property
    def level1_tokens(self) -> int:
        return estimate_tokens(self.level1)

    @property
    def body_tokens(self) -> int:
        return estimate_tokens(self.body)


def parse_skill_md(text: str, path: Path) -> Skill:
    if not text.startswith("---"):
        raise ValueError(f"{path}: missing YAML frontmatter")
    _, front, body = text.split("---", 2)
    meta = {}
    for line in front.strip().splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            meta[k.strip()] = v.strip()
    return Skill(name=meta.get("name", ""), description=meta.get("description", ""),
                 body=body.strip(), path=path)


def validate(skill: Skill) -> list[str]:
    errors = []
    if not skill.name:
        errors.append("name is required")
    elif not re.fullmatch(r"[a-z0-9-]+", skill.name):
        errors.append(f"name '{skill.name}' must be kebab-case")
    if not skill.description:
        errors.append("description is required (it is the routing trigger)")
    elif not MIN_DESC <= len(skill.description) <= MAX_DESC:
        errors.append(f"description must be {MIN_DESC}-{MAX_DESC} chars, got {len(skill.description)}")
    elif "use when" not in skill.description.lower():
        errors.append("description should state trigger phrases ('Use when ...')")
    if len(skill.body) < 200:
        errors.append("body too thin: workflow, guardrails and output format expected")
    return errors


class SkillRegistry:
    def __init__(self, skills_dir: Path):
        self.skills: dict[str, Skill] = {}
        for md in sorted(Path(skills_dir).glob("*/SKILL.md")):
            skill = parse_skill_md(md.read_text(), md.parent)
            skill.references = sorted((md.parent / "references").glob("*.md")) \
                if (md.parent / "references").exists() else []
            skill.scripts = sorted((md.parent / "scripts").glob("*.py")) \
                if (md.parent / "scripts").exists() else []
            errors = validate(skill)
            if errors:
                raise ValueError(f"{md}: " + "; ".join(errors))
            if skill.name in self.skills:
                raise ValueError(f"duplicate skill name: {skill.name}")
            self.skills[skill.name] = skill
        if not self.skills:
            raise ValueError(f"no skills found under {skills_dir}")
        self._idf = self._build_idf()

    def _build_idf(self) -> dict[str, float]:
        df = Counter()
        for s in self.skills.values():
            df.update(set(tokens(s.name.replace("-", " ") + " " + s.description)))
        n = len(self.skills)
        return {t: math.log((n + 1) / (c + 0.5)) + 1 for t, c in df.items()}

    def _score(self, query: str, skill: Skill) -> float:
        q = Counter(tokens(query))
        doc = Counter(tokens(skill.name.replace("-", " ") + " " + skill.description))
        num = sum(q[t] * doc.get(t, 0) * self._idf.get(t, 1.0) ** 2 for t in q)
        den = math.sqrt(sum((c * self._idf.get(t, 1.0)) ** 2 for t, c in doc.items())) or 1.0
        return num / den

    def route(self, query: str, threshold: float = 0.35) -> tuple[Skill | None, float]:
        ranked = sorted(((self._score(query, s), s) for s in self.skills.values()),
                        key=lambda x: -x[0])
        score, skill = ranked[0]
        return (skill, score) if score >= threshold else (None, score)

    # --- progressive disclosure ---
    def level1_catalog(self) -> str:
        return "\n".join(s.level1 for s in self.skills.values())

    def load_skill(self, name: str) -> str:
        """Level 2: full body, only when the skill is selected."""
        if name not in self.skills:
            return f"Unknown skill '{name}'. Available: {', '.join(self.skills)}"
        return self.skills[name].body

    def load_reference(self, name: str, filename: str) -> str:
        """Level 3: a reference file inside a skill, on demand."""
        skill = self.skills[name]
        for ref in skill.references:
            if ref.name == filename:
                return ref.read_text()
        return f"No reference '{filename}' in {name}. Have: {[r.name for r in skill.references]}"

    def budget(self, selected: str | None) -> dict:
        """Tokens in prompt with disclosure vs loading every skill body."""
        level1 = sum(s.level1_tokens for s in self.skills.values())
        all_bodies = sum(s.body_tokens for s in self.skills.values())
        chosen = self.skills[selected].body_tokens if selected else 0
        with_disclosure = level1 + chosen
        return {"level1_tokens": level1, "selected_body_tokens": chosen,
                "with_disclosure": with_disclosure, "load_everything": all_bodies,
                "saved_tokens": all_bodies - with_disclosure,
                "saved_pct": round(100 * (all_bodies - with_disclosure) / all_bodies, 1)}
