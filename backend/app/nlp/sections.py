"""Resume section segmentation and candidate-profile extraction.

Uses spaCy named entities to locate the candidate's name when the model is
available, and falls back to a layout heuristic otherwise.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field

from . import preprocess

SECTION_ALIASES: dict[str, list[str]] = {
    "education": ["education", "academic", "academics", "qualification", "qualifications"],
    "skills": ["skills", "technical skills", "core skills", "competencies", "skill set", "technologies", "tech stack"],
    "experience": [
        "experience",
        "work experience",
        "professional experience",
        "employment",
        "internships",
        "internship",
        "work history",
    ],
    "projects": ["projects", "project", "academic projects", "personal projects"],
    "certifications": ["certifications", "certificates", "courses", "certification", "training"],
    "achievements": [
        "achievements",
        "awards",
        "activities",
        "honors",
        "honours",
        "extracurricular",
        "achievements activities",
        "achievements & activities",
        "accomplishments",
    ],
}

_SECTION_KEYS = (
    "education",
    "skills",
    "experience",
    "projects",
    "certifications",
    "achievements",
)

_BULLET_RE = re.compile(r"^[\s\u2022\u2023\u25CF\u25AA\u25E6\u2043\u2219*\u00B7-]+")
_CLEAN_RE = re.compile(r"[^a-zA-Z& ]")
_STRONG_VERB_RE = re.compile(
    r"\b(led|built|designed|developed|shipped|created|implemented|launched|"
    r"coordinated|organized|organised|presented|automated|improved|increased|"
    r"reduced|delivered|managed|analysed|analyzed|drove|owned)\b",
    re.IGNORECASE,
)
_WEAK_RE = re.compile(r"\b(basic|learning|in progress|beginner|familiar|exposure)\b", re.IGNORECASE)


def normalize_line(line: str) -> str:
    return _BULLET_RE.sub("", line).strip()


def match_section(line: str) -> str | None:
    cleaned = _CLEAN_RE.sub(" ", line)
    cleaned = " ".join(cleaned.split()).strip().lower()
    if not cleaned or len(cleaned.split()) > 4:
        return None
    for key, patterns in SECTION_ALIASES.items():
        if cleaned in patterns:
            return key
    # tolerate singular/plural mismatch ("PROJECT" vs "projects")
    for key, patterns in SECTION_ALIASES.items():
        if any(cleaned == p.rstrip("s") for p in patterns):
            return key
    return None


def split_sections(text: str) -> dict[str, list[str]]:
    sections: dict[str, list[str]] = {k: [] for k in _SECTION_KEYS}
    sections["header"] = []
    current = "header"
    for raw in re.split(r"\r?\n", text):
        line = normalize_line(raw)
        if not line:
            continue
        section = match_section(line)
        if section:
            current = section
            continue
        sections[current].append(line)
    return sections


def group_entries(lines: list[str]) -> list[str]:
    """Group flat lines into entries; a short title-like line starts one."""
    entries: list[str] = []
    for raw in lines:
        line = normalize_line(raw)
        if not line:
            continue
        words = len(line.split())
        looks_like_title = not line.endswith((".", "?", "!")) and words <= 12 and not line[:1].islower()
        if not entries or looks_like_title:
            entries.append(line)
        else:
            entries[-1] = f"{entries[-1]} {line}"
    return entries


def title_case(value: str) -> str:
    out = []
    for word in value.split():
        if len(word) <= 3 and word.isupper():
            out.append(word)
        else:
            out.append(word[:1].upper() + word[1:].lower())
    return " ".join(out)


def looks_like_name(line: str) -> bool:
    if len(line) > 48:
        return False
    if re.search(r"[@|/\\0-9:]", line):
        return False
    words = line.split()
    if not 2 <= len(words) <= 4:
        return False
    pat = re.compile(r"^[A-Za-z][A-Za-z.'-]*$")
    return bool(pat.match(words[0]) and pat.match(words[1]))


def evidence_level(line: str) -> str:
    if _STRONG_VERB_RE.search(line):
        return "Strong"
    if _WEAK_RE.search(line):
        return "Developing"
    if len(line.split()) >= 8:
        return "Intermediate"
    return "Developing"


@dataclass
class DerivedProfile:
    name: str
    headline: str | None
    education: list[str]
    experience: list[str]
    projects: list[str]
    certifications: list[str]
    achievements: list[str]
    skills_section_tokens: list[str]
    sections: dict[str, list[str]]
    entities: dict[str, list[str]] = field(default_factory=dict)

    @property
    def section_count(self) -> int:
        return sum(1 for key in _SECTION_KEYS if self.sections.get(key))

    def all_text(self) -> str:
        parts: list[str] = []
        for key in ("header", *_SECTION_KEYS):
            parts.extend(self.sections.get(key, []))
        return "\n".join(parts)


def _explicit_skill_tokens(skills_lines: list[str]) -> list[str]:
    tokens: list[str] = []
    for line in skills_lines:
        for raw in re.split(r"[,;|/]", line):
            token = re.sub(r"\(.*?\)", "", raw).strip()
            if 1 < len(token) < 40:
                tokens.append(token)
    return tokens[:40]


def derive_profile(resume_text: str) -> DerivedProfile:
    sections = split_sections(resume_text)
    header = sections.get("header", [])

    # --- candidate name: prefer spaCy PERSON entity, fall back to heuristic --
    name: str | None = None
    entities = preprocess.named_entities("\n".join(header[:8]) or resume_text[:400])
    for person in entities.get("PERSON", []):
        if looks_like_name(person):
            name = title_case(person)
            break
    if name is None:
        for line in header:
            if looks_like_name(line):
                name = title_case(line)
                break
    if name is None:
        name = "Your resume"

    headline = next(
        (
            line
            for line in header
            if line != name and len(line) <= 90 and "|" not in line and "@" not in line
        ),
        None,
    )

    return DerivedProfile(
        name=name,
        headline=headline if headline and not looks_like_name(headline) else None,
        education=group_entries(sections.get("education", [])),
        experience=group_entries(sections.get("experience", [])),
        projects=group_entries(sections.get("projects", [])),
        certifications=group_entries(sections.get("certifications", [])),
        achievements=group_entries(sections.get("achievements", [])),
        skills_section_tokens=_explicit_skill_tokens(sections.get("skills", [])),
        sections=sections,
        entities=entities,
    )
