"""Roadmap generation: a phased plan toward the chosen career."""

from __future__ import annotations

from ..knowledge import CareerProfile


def build_roadmap(analysis: dict, career_name: str, career: CareerProfile | None) -> dict:
    gaps = analysis.get("skill_gaps", [])
    high = [g["skill"] for g in gaps if g["priority"] == "High"]
    medium = [g["skill"] for g in gaps if g["priority"] == "Medium"]
    foundational = [g["skill"] for g in gaps if g["priority"] == "Foundational"]

    matched = _matched_top_career(analysis, career_name)
    readiness = matched.get("match_score", analysis.get("score", {}).get("overall", 50))
    core = career["core_skills"][:4] if career else []
    beginner = career["beginner_skills"][:3] if career else foundational[:3]

    gap_count = len(high) + len(medium)
    if gap_count <= 2:
        timeframe = "8-10 weeks"
    elif gap_count <= 5:
        timeframe = "12-16 weeks"
    else:
        timeframe = "16-24 weeks"

    phases = [
        {
            "number": 1,
            "title": "Foundation & Vocabulary",
            "duration": "Weeks 1-3",
            "goal": f"Get comfortable with the core language of {career_name} before building anything complex.",
            "learn": beginner or core[:3] or ["Core terminology", "How the role operates day to day"],
            "build": ["A one-page glossary of key terms in your own words"],
            "outcome": f"You can explain what a {career_name} does and the tools they use.",
        },
        {
            "number": 2,
            "title": "Core Skill Sprint",
            "duration": "Weeks 4-8",
            "goal": "Close the most visible evidence gaps with focused, repeatable practice.",
            "learn": (high or core)[:3] or ["Your chosen core skill area"],
            "build": [
                f"A guided exercise for each of: {', '.join((high or core)[:2]) or 'your focus skills'}"
            ],
            "outcome": "Your resume can point to hands-on practice for the top gaps.",
        },
        {
            "number": 3,
            "title": "Portfolio Proof",
            "duration": "Weeks 9-12",
            "goal": f"Produce one finished project that a {career_name} would recognise as real work.",
            "learn": (medium or core[2:4])[:2] or ["End-to-end delivery"],
            "build": [
                f"One end-to-end {career_name} project with a written summary of what you did and the outcome"
            ],
            "outcome": "You have a portfolio piece with measurable, describable results.",
        },
        {
            "number": 4,
            "title": "Position & Interview",
            "duration": "Weeks 13-16",
            "goal": "Turn your evidence into applications, stories and confident interviews.",
            "learn": ["Resume tailoring", "Storytelling with evidence", "Interview structure"],
            "build": [
                "A tailored resume version for this role",
                "Three STAR stories drawn from your projects",
            ],
            "outcome": f"You can evidence your fit for a {career_name} role in an interview.",
        },
    ]

    strongest = matched.get("strongest_evidence", "")
    summary = (
        f"A {timeframe} plan toward {career_name}, starting from a readiness signal of "
        f"{readiness}/100. "
        + (f"It builds on evidence such as: {strongest} " if strongest else "")
        + f"Focus first on {', '.join((high + medium)[:3]) or 'strengthening your strongest evidence'}."
    )

    return {
        "career": career_name,
        "timeframe": timeframe,
        "readiness": readiness,
        "summary": summary,
        "phases": phases,
    }


def _matched_top_career(analysis: dict, career_name: str) -> dict:
    for match in analysis.get("career_matches", []):
        if match["career"].lower() == career_name.lower():
            return match
    return analysis.get("career_matches", [{}])[0] if analysis.get("career_matches") else {}
