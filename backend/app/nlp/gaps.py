"""Skill-gap analysis: what the target career needs that the resume lacks."""

from __future__ import annotations

from ..knowledge import CareerProfile
from .matching import skill_matches


def build_gaps(
    top_match: dict,
    career: CareerProfile | None,
    resume_skills: list[str],
) -> list[dict]:
    gaps: list[dict] = []
    seen: set[str] = set()

    def push(skill: str, priority: str, why: str, action: str) -> None:
        key = skill.lower().strip()
        if not key or key in seen:
            return
        seen.add(key)
        gaps.append(
            {"skill": skill, "priority": priority, "why": why, "recommended_action": action}
        )

    core_lower = [c.lower() for c in (career["core_skills"] if career else [])]
    for skill in top_match.get("missing_skills", []):
        is_core = skill.lower() in core_lower
        push(
            skill,
            "High" if is_core else "Medium",
            f"This comes up repeatedly for {top_match['career']}, and your resume doesn't evidence it yet.",
            f"Build one focused exercise or project that produces visible evidence of {skill}.",
        )

    for skill in (career["beginner_skills"] if career else []):
        if skill_matches(skill, resume_skills):
            continue
        push(
            skill,
            "Foundational",
            f"A base stepping stone toward {top_match['career']} that your resume hasn't covered yet.",
            f"Spend a week on the fundamentals of {skill} and document what you produce.",
        )

    order = {"High": 0, "Medium": 1, "Foundational": 2}
    gaps.sort(key=lambda g: order.get(g["priority"], 3))
    return gaps[:8]
