"""MapCa deterministic scoring framework.

The framework is deliberately transparent: fractions (0-100) are produced by
the analysis layer and the weighted 100-point total is always computed here,
so the numbers are reproducible and auditable.
"""

from __future__ import annotations

SCORE_WEIGHTS: dict[str, int] = {
    "skills_evidence": 20,
    "projects": 20,
    "education": 10,
    "experience": 15,
    "achievements": 10,
    "structure": 10,
    "career_alignment": 15,
}

SCORE_LABELS: dict[str, str] = {
    "skills_evidence": "Skills Evidence",
    "projects": "Projects",
    "education": "Education",
    "experience": "Experience",
    "achievements": "Achievements",
    "structure": "Structure",
    "career_alignment": "Career Alignment",
}

MATCH_FACTOR_WEIGHTS: dict[str, int] = {
    "technical": 25,
    "experience": 20,
    "projects": 15,
    "education": 15,
    "soft_skills": 10,
    "tools_domain": 15,
}

MATCH_FACTOR_LABELS: dict[str, str] = {
    "technical": "Technical alignment",
    "experience": "Experience alignment",
    "projects": "Project alignment",
    "education": "Education alignment",
    "soft_skills": "Soft skills",
    "tools_domain": "Tools/domain skills",
}


def clamp100(value: float) -> int:
    return int(min(100, max(0, round(value))))


def compute_match_score(factors: dict[str, float]) -> int:
    """Weighted career match score (0-100) from factor alignments."""
    weighted = 0.0
    for key, weight in MATCH_FACTOR_WEIGHTS.items():
        weighted += clamp100(factors.get(key, 0)) * weight
    return int(round(weighted / 100))


def match_label(score: int) -> str:
    """Career match labels. Never presented as employment probability."""
    if score >= 90:
        return "Strong Match"
    if score >= 75:
        return "Good Match"
    if score >= 60:
        return "Potential Match"
    return "Limited Evidence"


def score_label(overall: int) -> str:
    """Resume quality label — an indicator only, never a hiring guarantee."""
    if overall >= 90:
        return "Excellent"
    if overall >= 80:
        return "Very Good"
    if overall >= 70:
        return "Good"
    if overall >= 60:
        return "Average"
    if overall >= 40:
        return "Needs Improvement"
    return "Poor"


def score_tone(overall: int) -> str:
    if overall >= 80:
        return "strong"
    if overall >= 60:
        return "good"
    if overall >= 40:
        return "improve"
    return "weak"


def match_tone(label: str) -> str:
    return {
        "Strong Match": "strong",
        "Good Match": "good",
        "Potential Match": "medium",
    }.get(label, "low")


def compute_overall_score(fractions: dict[str, float], explanations: dict[str, str] | None = None) -> dict:
    """Turn per-category fractions into points + a transparent 100-point total."""
    explanations = explanations or {}
    categories = []
    for key, weight in SCORE_WEIGHTS.items():
        fraction = clamp100(fractions.get(key, 0))
        categories.append(
            {
                "key": key,
                "label": SCORE_LABELS[key],
                "max": weight,
                "points": int(round(fraction * weight / 100)),
                "explanation": explanations.get(key, ""),
            }
        )
    overall = sum(c["points"] for c in categories)
    return {"overall": overall, "label": score_label(overall), "categories": categories}
