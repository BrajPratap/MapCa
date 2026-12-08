"""Analysis orchestrator.

``analyze_resume`` is the single entry point that ties the NLP layers
together and returns a dict matching ``schemas.AnalysisResult``.
"""

from __future__ import annotations

from datetime import datetime, timezone

from . import matching, preprocess, scoring
from .future_skills import build_future_skills
from .gaps import build_gaps
from .job_fit import build_target_job_fit
from .resources import status as nlp_status
from .roadmap import build_roadmap
from .sections import DerivedProfile, derive_profile
from .skills import ExtractedSkill, extract_skills


def _fractions(profile: DerivedProfile, skills: list[ExtractedSkill], top_score: int) -> dict[str, float]:
    evidenced = sum(1 for s in skills if s.evidence_level != "Foundational")
    return {
        "skills_evidence": 40 + evidenced * 8,
        "projects": 10 + len(profile.projects) * 35,
        "education": 80 if profile.education else 20,
        "experience": 10 + len(profile.experience) * 30,
        "achievements": 10 + len(profile.achievements) * 30,
        "structure": profile.section_count / 6 * 100,
        "career_alignment": top_score,
    }


def _explanations(profile: DerivedProfile, skills: list[ExtractedSkill]) -> dict[str, str]:
    evidenced = sum(1 for s in skills if s.evidence_level != "Foundational")
    return {
        "skills_evidence": (
            f"{evidenced} skill{'s' if evidenced != 1 else ''} are backed by concrete project, role or coursework evidence."
            if evidenced
            else "Skills are listed but not yet backed by project or role evidence — add outcomes to strengthen this."
        ),
        "projects": (
            f"{len(profile.projects)} project{'s' if len(profile.projects) != 1 else ''} found. Adding measurable outcomes would raise this further."
            if profile.projects
            else "No projects found. A small, finished project is the fastest way to add evidence."
        ),
        "education": "Education details are present and readable." if profile.education else "Add your degree, coursework or training.",
        "experience": (
            f"{len(profile.experience)} experience entr{'y' if len(profile.experience) == 1 else 'ies'} found."
            if profile.experience
            else "No work, internship or leadership experience is evidenced yet."
        ),
        "achievements": (
            f"{len(profile.achievements)} achievement or activity found."
            if profile.achievements
            else "Add awards, activities or competitions."
        ),
        "structure": f"{profile.section_count}/6 standard resume sections detected.",
        "career_alignment": "Alignment reflects how much of a target career's core skills your resume already evidences.",
    }


def _recommended_actions(
    profile: DerivedProfile,
    skills: list[ExtractedSkill],
    gaps: list[dict],
    score: dict,
) -> list[str]:
    """Concrete, evidence-based next steps derived from the actual resume.

    Only recommends things the resume is missing or weak on — never invents
    fake achievements or experience.
    """
    actions: list[str] = []
    cats = {c["key"]: c for c in score.get("categories", [])}

    # --- Skills evidence: suggest adding outcomes to listed skills ---
    foundational = [s.name for s in skills if s.evidence_level == "Foundational"]
    if foundational:
        sample = ", ".join(foundational[:3])
        actions.append(
            f"Add project, role or coursework outcomes for {sample} — right now they are listed without evidence."
        )

    # --- Projects: if missing or weak, suggest one focused project ---
    proj_cat = cats.get("projects")
    if not profile.projects:
        actions.append(
            "Build one finished, documented project (even small) and describe the problem, your approach and the result."
        )
    elif proj_cat and proj_cat["points"] < proj_cat["max"] * 0.6:
        actions.append(
            "Strengthen project descriptions: include the tech stack, your role, measurable outcomes and links if available."
        )

    # --- Experience: freshers get project/leadership suggestions, not penalty ---
    if not profile.experience:
        actions.append(
            "No formal experience yet — add internships, freelance work, hackathons or leadership roles to show impact."
        )

    # --- Education ---
    if not profile.education:
        actions.append("Add your degree, relevant coursework and any training or certifications.")

    # --- Achievements ---
    if not profile.achievements:
        actions.append("List awards, competitions, publications or extracurricular achievements to differentiate yourself.")

    # --- ATS / Structure ---
    struct_cat = cats.get("structure")
    if profile.section_count < 5:
        actions.append(
            "Use clear ATS-friendly section headings (Summary, Experience, Projects, Skills, Education) for better readability."
        )

    # --- Career alignment: act on top skill gaps ---
    for gap in gaps[:3]:
        actions.append(gap["recommended_action"])

    # Fallback so there is always at least one action
    if not actions:
        actions.append("Your resume is well-evidenced — keep content current and tailor keywords to each target role.")

    return actions[:6]


def _strengths(profile: DerivedProfile, skills: list[ExtractedSkill]) -> list[str]:
    out: list[str] = []
    strong = [s.name for s in skills if s.evidence_level == "Strong"][:4]
    if strong:
        out.append(f"Outcome-oriented evidence for {', '.join(strong)}.")
    if profile.projects:
        out.append(f"{len(profile.projects)} project{'s' if len(profile.projects) != 1 else ''} documented.")
    if profile.experience:
        out.append("Work or internship experience is present and readable.")
    if profile.achievements:
        out.append("Achievements and activities add supporting evidence.")
    if not out:
        out.append("Your resume has a clear structure to build on.")
    return out[:4]


def _improvements(profile: DerivedProfile, skills: list[ExtractedSkill], gaps: list[dict]) -> list[dict]:
    out: list[dict] = []
    if not profile.projects:
        out.append({"title": "Add a project", "detail": "One finished project is the fastest way to create evidence."})
    if not profile.experience:
        out.append({"title": "Evidence your experience", "detail": "Add internships, part-time work or leadership roles."})
    if not profile.education:
        out.append({"title": "Add education", "detail": "List your degree, coursework or training."})
    for gap in gaps[:2]:
        out.append({"title": f"Strengthen {gap['skill']}", "detail": gap["recommended_action"]})
    if profile.section_count < 5:
        out.append({"title": "Complete your sections", "detail": "Aim for education, skills, experience, projects and achievements."})
    return out[:5]


def analyze_resume(
    *,
    resume_text: str,
    file_name: str,
    is_demo: bool,
    target: dict | None = None,
) -> dict:
    profile = derive_profile(resume_text)
    skills = extract_skills(profile)
    resume_skill_names = [s.name for s in skills]

    career_matches = matching.rank_careers(profile, skills, top_n=3)
    top_score = career_matches[0]["match_score"] if career_matches else 50

    fractions = _fractions(profile, skills, top_score)
    score = scoring.compute_overall_score(fractions, _explanations(profile, skills))

    top_match = career_matches[0] if career_matches else {"career": "", "missing_skills": []}
    top_career = matching.career_by_name(top_match["career"]) if top_match.get("career") else None
    gaps = build_gaps(top_match, top_career, resume_skill_names)

    result: dict = {
        "file_name": file_name,
        "analyzed_at": datetime.now(timezone.utc).isoformat(),
        "is_demo": is_demo,
        "engine": "local-nlp",
        "candidate": {
            "name": profile.name,
            "headline": profile.headline,
            "education": profile.education,
            "experience": profile.experience,
            "projects": profile.projects,
            "certifications": profile.certifications,
            "achievements": profile.achievements,
        },
        "skills": [
            {
                "name": s.name,
                "category": s.category,
                "evidence": s.evidence,
                "evidence_level": s.evidence_level,
                "source": s.source,
            }
            for s in skills
        ],
        "score": score,
        "strengths": _strengths(profile, skills),
        "improvements": _improvements(profile, skills, gaps),
        "recommended_actions": _recommended_actions(profile, skills, gaps, score),
        "career_matches": career_matches,
        "skill_gaps": gaps,
        "target_job_fit": None,
        "nlp": {
            "backends": nlp_status(),
            "sentences": len(preprocess.sentences(profile.all_text())),
            "content_terms": len(preprocess.keyword_set(profile.all_text())),
            "sections_detected": profile.section_count,
        },
    }

    if target and not (not target.get("companyName", "").strip() or not target.get("targetRole", "").strip()):
        result["target_job_fit"] = build_target_job_fit(
            target=target,
            candidate_name=profile.name,
            skills=result["skills"],
            overall_score=score["overall"],
        )

    return result


def make_roadmap(analysis: dict, career_name: str) -> dict:
    return build_roadmap(analysis, career_name, matching.career_by_name(career_name))


def make_future_skills(analysis: dict, career_name: str) -> dict:
    return build_future_skills(analysis, career_name, matching.career_by_name(career_name))
