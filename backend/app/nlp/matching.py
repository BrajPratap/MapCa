"""Career matching.

Combines a **scikit-learn TF-IDF + cosine-similarity** model over the curated
career corpus with the transparent coverage/factor framework, so the final
score is explainable and the model only nudges the ranking.
"""

from __future__ import annotations

import math
from collections import Counter

from ..knowledge import CAREER_DATASET, CareerProfile
from . import scoring
from .sections import DerivedProfile
from .skills import ExtractedSkill

# How much the TF-IDF similarity is allowed to influence the technical factor.
_SIMILARITY_BLEND = 0.25


def _career_document(career: CareerProfile) -> str:
    parts = [
        career["name"],
        career["name"],  # weight the title
        career["description"],
        " ".join(career["core_skills"]),
        " ".join(career["core_skills"]),
        " ".join(career["supporting_skills"]),
        " ".join(career["soft_skills"]),
        " ".join(career["common_tools"]),
        " ".join(career["education_paths"]),
    ]
    return " ".join(parts)


def skill_matches(career_skill: str, resume_skills: list[str]) -> bool:
    target = career_skill.lower().strip()
    if not target:
        return False
    for skill in resume_skills:
        if not skill:
            continue
        s = skill.lower().strip()
        if target == s or target in s or s in target:
            return True
    return False


def coverage(items: list[str], resume_skills: list[str]) -> float:
    if not items:
        return 0.0
    hits = sum(1 for item in items if skill_matches(item, resume_skills))
    return hits / len(items) * 100


# --------------------------------------------------------------------------- #
# TF-IDF similarity (scikit-learn, with a dependency-free fallback)
# --------------------------------------------------------------------------- #
def _cosine_matrix_similarity(corpus: list[str], query: str) -> list[float]:
    """Cosine similarity of ``query`` against each corpus document."""
    try:
        from sklearn.feature_extraction.text import TfidfVectorizer  # noqa: PLC0415
        from sklearn.metrics.pairwise import cosine_similarity  # noqa: PLC0415

        vectorizer = TfidfVectorizer(
            stop_words="english",
            ngram_range=(1, 2),
            sublinear_tf=True,
            min_df=1,
        )
        matrix = vectorizer.fit_transform([*corpus, query])
        sims = cosine_similarity(matrix[-1], matrix[:-1]).ravel()
        return [float(s) for s in sims]
    except Exception:  # pragma: no cover - fallback path
        return _manual_tfidf_similarity(corpus, query)


def _tokenize(text: str) -> list[str]:
    return [t for t in "".join(c.lower() if c.isalnum() else " " for c in text).split() if len(t) > 2]


def _manual_tfidf_similarity(corpus: list[str], query: str) -> list[float]:
    docs = [_tokenize(doc) for doc in corpus]
    query_tokens = _tokenize(query)
    df: Counter[str] = Counter()
    for doc in docs:
        for token in set(doc):
            df[token] += 1
    n = len(docs) + 1

    def vec(tokens: list[str]) -> dict[str, float]:
        tf = Counter(tokens)
        return {t: (1 + math.log(c)) * math.log(n / (1 + df.get(t, 0))) for t, c in tf.items()}

    q = vec(query_tokens)
    out: list[float] = []
    for doc in docs:
        d = vec(doc)
        common = set(q) & set(d)
        dot = sum(q[t] * d[t] for t in common)
        norm = math.sqrt(sum(v * v for v in q.values())) * math.sqrt(sum(v * v for v in d.values()))
        out.append(dot / norm if norm else 0.0)
    return out


def _resume_query(profile: DerivedProfile, skills: list[ExtractedSkill]) -> str:
    skill_terms = " ".join(
        f"{s.name} {s.category}" for s in skills
    )
    return f"{profile.all_text()}\n{skill_terms}"


def career_factors(
    career: CareerProfile,
    profile: DerivedProfile,
    resume_skills: list[str],
    similarity: float,
) -> dict[str, int]:
    soft = coverage(career["soft_skills"], resume_skills)
    tools = coverage(career["common_tools"], resume_skills)
    technical = coverage(career["core_skills"], resume_skills)
    technical = technical * (1 - _SIMILARITY_BLEND) + (similarity * 100) * _SIMILARITY_BLEND

    return {
        "technical": scoring.clamp100(technical),
        "experience": scoring.clamp100(len(profile.experience) * 28 + soft * 0.3),
        "projects": scoring.clamp100(
            technical * 0.6 + (40 if profile.projects else 0)
        ),
        "education": scoring.clamp100(
            (60 + coverage(career["education_paths"], resume_skills) * 0.4)
            if profile.education
            else 25
        ),
        "soft_skills": scoring.clamp100(soft),
        "tools_domain": scoring.clamp100(tools),
    }


def rank_careers(
    profile: DerivedProfile,
    skills: list[ExtractedSkill],
    top_n: int = 3,
) -> list[dict]:
    """Return the best-matching careers, richest evidence first."""
    resume_skills = [s.name for s in skills]
    corpus = [_career_document(c) for c in CAREER_DATASET]
    sims = _cosine_matrix_similarity(corpus, _resume_query(profile, skills))

    matches: list[dict] = []
    for career, similarity in zip(CAREER_DATASET, sims):
        factors = career_factors(career, profile, resume_skills, similarity)
        score = scoring.compute_match_score(factors)
        matched_core = [s for s in career["core_skills"] if skill_matches(s, resume_skills)]
        matched_soft = [s for s in career["soft_skills"] if skill_matches(s, resume_skills)]
        missing = [
            s
            for s in [*career["core_skills"], *career["supporting_skills"]]
            if not skill_matches(s, resume_skills)
        ]

        why: list[str] = []
        if matched_core:
            why.append(
                f"Your resume evidences {', '.join(matched_core[:3])} — core skills for this path."
            )
        if matched_soft:
            why.append(f"Evidence of {' and '.join(matched_soft[:2])} supports this direction.")
        if profile.projects:
            why.append(
                f"{len(profile.projects)} project{'s' if len(profile.projects) != 1 else ''} give you material to build on."
            )
        if not why:
            why.append(
                "There is limited direct evidence yet — treat this as a direction to explore and build toward."
            )

        strongest = matched_core[0] if matched_core else (skills[0].name if skills else "General coursework")
        strongest_evidence = ""
        core_lower = [c.lower() for c in career["core_skills"]]
        for skill in skills:
            if skill_matches(skill.name, core_lower):
                strongest = skill.name
                strongest_evidence = skill.evidence
                break

        matches.append(
            {
                "career": career["name"],
                "match_score": score,
                "match_label": scoring.match_label(score),
                "factors": factors,
                "why": why[:4],
                "strongest_evidence": strongest_evidence
                or f"Your resume shows work connected to {strongest}.",
                "missing_skills": missing[:5],
                "similarity": round(float(similarity), 4),
            }
        )

    matches.sort(key=lambda m: (-m["match_score"], -m["similarity"]))
    return matches[:top_n]


def career_by_name(name: str) -> CareerProfile | None:
    target = name.strip().lower()
    return next((c for c in CAREER_DATASET if c["name"].lower() == target), None)
