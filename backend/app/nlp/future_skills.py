"""Emerging/future-skills report for the chosen career."""

from __future__ import annotations

from ..knowledge import FUTURE_SKILLS_CATALOG, CareerProfile

_CATALOG = {item["name"].lower(): item["summary"] for item in FUTURE_SKILLS_CATALOG}

_FOUNDATION = {"data literacy", "cloud fundamentals"}


def _summary(name: str) -> str:
    return _CATALOG.get(name.lower(), "An emerging capability increasingly expected in this field.")


def build_future_skills(analysis: dict, career_name: str, career: CareerProfile | None) -> dict:
    matched = _match_for(analysis, career_name)
    evidenced = {s["name"].lower() for s in analysis.get("skills", [])}

    chosen = [s for s in (career["future_skills"] if career else [])]
    if not chosen:
        chosen = [item["name"] for item in FUTURE_SKILLS_CATALOG[:3]]

    used: set[str] = set()
    skills: list[dict] = []

    for name in chosen:
        key = name.lower()
        used.add(key)
        strengths = (
            f"You already evidence related skills, so {name} is a natural extension."
            if evidenced
            else f"Building {name} early puts you ahead of peers entering {career_name}."
        )
        skills.append(
            {
                "name": name,
                "group": "High Relevance",
                "summary": _summary(name),
                "why_it_matters": f"{name} is directly reshaping expectations for {career_name} roles.",
                "how_it_strengthens": strengths,
            }
        )

    emerging = [item for item in FUTURE_SKILLS_CATALOG if item["name"].lower() not in used]
    emerging = [e for e in emerging if e["name"].lower() not in _FOUNDATION][:3]
    for item in emerging:
        used.add(item["name"].lower())
        skills.append(
            {
                "name": item["name"],
                "group": "Emerging",
                "summary": item["summary"],
                "why_it_matters": f"Adjacent to {career_name} and growing quickly across the industry.",
                "how_it_strengthens": f"Adds a differentiator beyond the standard {career_name} toolkit.",
            }
        )

    foundation = [item for item in FUTURE_SKILLS_CATALOG if item["name"].lower() in _FOUNDATION]
    for item in foundation:
        if item["name"].lower() in used:
            continue
        used.add(item["name"].lower())
        skills.append(
            {
                "name": item["name"],
                "group": "Foundation",
                "summary": item["summary"],
                "why_it_matters": "A baseline capability that makes every other modern skill easier to apply.",
                "how_it_strengthens": f"Underpins measurable results in any {career_name} role.",
            }
        )

    readiness = matched.get("match_score", analysis.get("score", {}).get("overall", 50))
    overview = (
        f"These are the capabilities most likely to lift a {career_name} career over the next few years. "
        f"Your current alignment with {career_name} is {readiness}/100, so the items below are sequenced "
        "from highest to broadest relevance."
    )

    return {"career": career_name, "overview": overview, "skills": skills[:8]}


def _match_for(analysis: dict, career_name: str) -> dict:
    for match in analysis.get("career_matches", []):
        if match["career"].lower() == career_name.lower():
            return match
    return {}
