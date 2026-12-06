"""Skill extraction.

Three complementary signals are combined:

1. **Keyword / lemma matching** against the curated ``SKILL_LIBRARY``.
2. **Explicit tokens** listed in the resume's own skills section.
3. **Semantic similarity** (Sentence-Transformers) that catches skills the
   resume describes in its own words but never names.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from functools import lru_cache

from ..knowledge import SKILL_LIBRARY
from . import preprocess, resources
from .sections import DerivedProfile, evidence_level

SEMANTIC_THRESHOLD = 0.42


@dataclass
class ExtractedSkill:
    name: str
    category: str
    evidence: str
    evidence_level: str
    source: str = "resume"  # "resume" | "listed" | "semantic"
    score: float = 0.0
    matched_terms: list[str] = field(default_factory=list)


def _evidence_lines(profile: DerivedProfile) -> list[tuple[str, str]]:
    """(line, source-section) pairs, strongest evidence first."""
    out: list[tuple[str, str]] = []
    out += [(t, "experience") for t in profile.experience]
    out += [(t, "projects") for t in profile.projects]
    out += [(t, "education") for t in profile.education]
    out += [(t, "certifications") for t in profile.certifications]
    out += [(t, "achievements") for t in profile.achievements]
    return out


def _find_evidence(lines: list[tuple[str, str]], keywords: list[str]) -> tuple[str, str] | None:
    for text, source in lines:
        low = text.lower()
        if any(k in low for k in keywords):
            return text, source
    return None


def _keyword_hit(haystacks: tuple[str, str], keywords: list[str]) -> tuple[bool, list[str]]:
    raw, lemmas = haystacks
    matched = []
    for kw in keywords:
        if kw in raw or kw in lemmas:
            matched.append(kw)
    return bool(matched), matched


def extract_skills(profile: DerivedProfile) -> list[ExtractedSkill]:
    full_text = profile.all_text()
    haystacks = (
        preprocess.normalized_text(full_text),
        preprocess.lemma_text(full_text),
    )
    evidence_lines = _evidence_lines(profile)

    found: dict[str, ExtractedSkill] = {}

    for entry in SKILL_LIBRARY:
        hit, matched_terms = _keyword_hit(haystacks, [k.lower() for k in entry["keywords"]])
        if not hit:
            continue
        evidence = _find_evidence(evidence_lines, [k.lower() for k in entry["keywords"]])
        found[entry["name"].lower()] = ExtractedSkill(
            name=entry["name"],
            category=entry["category"],
            evidence=evidence[0] if evidence else "Listed in the skills section (no project or role evidence found).",
            evidence_level=evidence_level(evidence[0]) if evidence else "Foundational",
            source="resume" if evidence else "listed",
            matched_terms=matched_terms,
        )

    # --- explicit tokens from the resume's skills section -------------------
    for token in profile.skills_section_tokens:
        key = token.lower().strip()
        if not key or key in found:
            continue
        lib = next(
            (
                l
                for l in SKILL_LIBRARY
                if l["name"].lower() == key or key in [k.lower() for k in l["keywords"]]
            ),
            None,
        )
        keywords = [k.lower() for k in lib["keywords"]] if lib else [key]
        evidence = _find_evidence(evidence_lines, keywords)
        found[key] = ExtractedSkill(
            name=lib["name"] if lib else token.title(),
            category=lib["category"] if lib else "Domain",
            evidence=evidence[0] if evidence else "Listed in the skills section (no project or role evidence found).",
            evidence_level=evidence_level(evidence[0]) if evidence else "Foundational",
            source="resume" if evidence else "listed",
            matched_terms=keywords,
        )

    # --- semantic pass (optional, needs sentence-transformers) --------------
    if resources.get_embedder() is not None:
        for skill in _semantic_skills(profile, evidence_lines, found):
            found.setdefault(skill.name.lower(), skill)

    return sorted(found.values(), key=lambda s: (-s.score, s.name))[:28]


@lru_cache(maxsize=8)
def _embed_texts(texts: tuple[str, ...]):
    embedder = resources.get_embedder()
    if embedder is None:
        return None
    import numpy as np  # noqa: PLC0415

    vectors = embedder.encode(list(texts), normalize_embeddings=True, show_progress_bar=False)
    return np.asarray(vectors)


def _skill_descriptions() -> tuple[str, ...]:
    return tuple(f"{e['name']}. {' '.join(e['keywords'])}. {e['category']} skill." for e in SKILL_LIBRARY)


def _semantic_skills(
    profile: DerivedProfile,
    evidence_lines: list[tuple[str, str]],
    found: dict[str, ExtractedSkill],
) -> list[ExtractedSkill]:
    """Catch skills described in the resume's own words but never named."""
    import numpy as np  # noqa: PLC0415

    sentences = preprocess.sentences(profile.all_text())
    sentences = [s for s in sentences if len(s.split()) >= 4][:60]
    if not sentences:
        return []

    sent_vecs = _embed_texts(tuple(sentences))
    skill_vecs = _embed_texts(_skill_descriptions())
    if sent_vecs is None or skill_vecs is None:
        return []

    results: list[ExtractedSkill] = []
    for idx, entry in enumerate(SKILL_LIBRARY):
        key = entry["name"].lower()
        if key in found:
            continue
        sims = sent_vecs @ skill_vecs[idx]
        best = int(np.argmax(sims))
        best_score = float(sims[best])
        if best_score < SEMANTIC_THRESHOLD:
            continue
        line = sentences[best]
        results.append(
            ExtractedSkill(
                name=entry["name"],
                category=entry["category"],
                evidence=line,
                evidence_level=evidence_level(line),
                source="semantic",
                score=best_score,
            )
        )
    results.sort(key=lambda s: -s.score)
    return results[:8]
