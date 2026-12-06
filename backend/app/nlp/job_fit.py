"""Target-job fit report.

Compares the resume against a specific company + role using only the details
the user supplied. It never claims a hire probability and never invents
sources: web research would require an external provider, so ``sources`` is
always empty and the disclaimer says so explicitly.
"""

from __future__ import annotations

import re

from .. import webfetch
from . import preprocess
from .scoring import clamp100

_SPLIT_RE = re.compile(r"[,;/&]|\band\b")
_NUMBER_START_RE = re.compile(r"^[0-9]")
_PAREN_RE = re.compile(r"\(.*?\)")


def _normalize(line: str) -> str:
    return re.sub(r"^[\s\u2022\u2023\u25CF\u25AA\u25E6\u2043\u2219*\u00b7-]+", "", line).strip()


def _default_requirements(role: str) -> list[str]:
    role = role or "this role"
    return [
        f"Core tools and methods commonly used by {role} professionals.",
        "The ability to turn information into clear, decision-ready work.",
        "Working effectively with stakeholders and communicating your reasoning.",
        "Evidence of hands-on practice (projects, internships or coursework).",
    ]


def build_target_job_fit(
    *,
    target: dict,
    candidate_name: str,
    skills: list[dict],
    overall_score: int,
) -> dict:
    company = (target.get("companyName") or "").strip()
    role = (target.get("targetRole") or "").strip()
    company_website = (target.get("companyWebsite") or "").strip()
    description = target.get("jobDescription") or ""
    posting_url = (target.get("jobPostingUrl") or "").strip()
    use_search = bool(target.get("useGoogleSearch"))

    # Fetch public company details and open positions from the company website.
    web_info = webfetch.fetch_company_info(company_website, role_hint=role) if company_website else None
    fetched_overview = (web_info or {}).get("overview", "")
    open_positions = (web_info or {}).get("open_positions", [])
    web_sources = (web_info or {}).get("sources", [])
    web_fetched = bool((web_info or {}).get("fetched"))

    jd_lines = [_normalize(l) for l in re.split(r"\r?\n", description)]
    jd_lines = [l for l in jd_lines if len(l) > 3]
    requirements = jd_lines[:8] or _default_requirements(role)

    jd_text = description.lower()
    resume_skill_names = [s["name"] for s in skills]
    resume_skill_lower = [n.lower() for n in resume_skill_names]

    matched = [n for n in dict.fromkeys(resume_skill_names) if not jd_text or n.lower() in jd_text]

    missing: list[str] = []
    source_lines = jd_lines or requirements
    for line in source_lines:
        for raw in _SPLIT_RE.split(line):
            token = _normalize(_PAREN_RE.sub("", raw)).strip()
            if not (3 < len(token) < 42) or _NUMBER_START_RE.match(token):
                continue
            if any(s in token.lower() for s in resume_skill_lower):
                continue
            if token not in missing:
                missing.append(token)
    missing = missing[:6]

    partial = [
        n
        for n in dict.fromkeys(resume_skill_names)
        if n not in matched and jd_text and n.split(" ")[0].lower() in jd_text
    ][:4]

    requirement_pool = len(matched) + len(missing)
    match_ratio = (len(matched) / requirement_pool) if requirement_pool else 0.5
    search_penalty = 0.85 if (use_search and not description) else 1.0
    overall_match = clamp100((45 + match_ratio * 55) * search_penalty)
    resume_quality = clamp100(overall_score)

    confidence = "Moderate" if description else "Low"
    competitiveness = "Strong" if overall_match >= 78 else "Moderate" if overall_match >= 58 else "Low"

    if use_search:
        company_overview = (
            f"{company or 'The company'} was not researched live — this build has no external "
            "search provider configured. The comparison below uses only the role details you supplied."
        )
    elif company_website and web_fetched and fetched_overview:
        company_overview = (
            f"Public overview fetched from {company_website}: {fetched_overview}"
        )
    elif company_website and not web_fetched:
        company_overview = (
            f"We couldn't reach {company_website} to fetch company details "
            "(the site may block automated requests or be temporarily unavailable). "
            "This comparison uses only the role details you supplied."
        )
    else:
        company_overview = (
            f"No public research was performed for {company or 'the company'}. "
            "This comparison uses only the role details you supplied."
        )

    strengths = [
        (
            f"Your resume already evidences {', '.join(matched[:4])}."
            if matched
            else "You have a documented base of skills to position against this role."
        ),
        f"Your overall resume evidence score is {resume_quality}/100.",
        (
            "At least one skill is supported by strong, outcome-oriented evidence."
            if any(s["evidence_level"] == "Strong" for s in skills)
            else "Your listed skills give a starting point to build role-specific evidence on."
        ),
    ]

    weaknesses = [
        (
            f"The posting items not clearly evidenced yet include: {', '.join(missing[:4])}."
            if missing
            else "No major requirement gaps were detected from the supplied details."
        ),
        (
            "Tailor your resume wording to mirror the role's own language."
            if description
            else "No job description was supplied, so requirements shown are general patterns."
        ),
    ]

    return {
        "candidate_name": candidate_name,
        "company_name": company,
        "target_role": role,
        "company_overview": company_overview,
        "role_requirements": requirements,
        "open_positions": open_positions,
        "overall_match_score": overall_match,
        "resume_quality_score": resume_quality,
        "competitiveness": competitiveness,
        "confidence_level": confidence,
        "matched_skills": matched[:8],
        "missing_skills": missing,
        "partial_match_skills": partial,
        "strengths": strengths,
        "weaknesses": weaknesses,
        "recommendations": [
            f"Rewrite your top 3 bullet points to mirror the language of the {role} role.",
            (
                f"Close the most visible gap first: {missing[0]}."
                if missing
                else "Quantify your impact with numbers wherever possible."
            ),
            "Add a short, tailored summary line at the top of your resume for this role.",
            "Prepare one story per requirement that shows a concrete outcome.",
        ],
        "interview_questions": [
            f"Walk me through a project that shows you can succeed as a {role}.",
            (
                f"How would you build the {missing[0]} skills you currently lack?"
                if missing
                else "Which of your skills would you deepen first, and why?"
            ),
            "Describe a time you used data or evidence to make a decision.",
            "How do you prioritise when requirements conflict?",
        ],
        "public_hiring_observations": [
            (
                "Public web search was requested but no external provider is configured in this build."
                if use_search
                else "Public web search was not requested, so no company research was performed."
            ),
            (
                f"Company details were fetched from {company_website}. "
                + (
                    f"{len(open_positions)} open position(s) were detected on the careers page."
                    if open_positions
                    else "No open positions could be parsed from the page."
                )
                if company_website and web_fetched
                else (
                    f"A company website ({company_website}) was supplied but could not be fetched."
                    if company_website
                    else "No company website was supplied."
                )
            ),
            "No private or internal hiring data was used for this report.",
            (
                f"You supplied a posting link ({posting_url}); requirements were taken from the text you pasted."
                if posting_url
                else "No job posting link was supplied."
            ),
        ],
        "sources": web_sources,
        "disclaimer": (
            "This report is an evidence-based comparison, not a hiring probability. "
            + (
                "Live public search was requested but is unavailable in this build, so no verified "
                "source links are provided. "
                if use_search
                else (
                    "Public company details were fetched from the website you supplied and may be "
                    "incomplete or out of date. "
                    if company_website and web_fetched
                    else ""
                )
            )
            + "No private company hiring data was used."
        ),
    }
