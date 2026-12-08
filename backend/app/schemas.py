"""Pydantic request/response models for the REST API."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

MatchFactorKey = Literal[
    "technical", "experience", "projects", "education", "soft_skills", "tools_domain"
]
ScoreCategoryKey = Literal[
    "skills_evidence",
    "projects",
    "education",
    "experience",
    "achievements",
    "structure",
    "career_alignment",
]
SkillEvidenceLevel = Literal["Strong", "Intermediate", "Developing", "Foundational"]
GapPriority = Literal["High", "Medium", "Foundational"]
MatchLabel = Literal["Strong Match", "Good Match", "Potential Match", "Limited Evidence"]


class JobTarget(BaseModel):
    model_config = ConfigDict(extra="ignore")

    companyName: str = Field(default="", max_length=160)
    targetRole: str = Field(default="", max_length=160)
    companyWebsite: str = Field(default="", max_length=2_000)
    jobDescription: str = Field(default="", max_length=20_000)
    jobPostingUrl: str = Field(default="", max_length=2_000)
    useGoogleSearch: bool = False

    def is_empty(self) -> bool:
        return not (self.companyName.strip() and self.targetRole.strip())


class AnalyzeRequest(BaseModel):
    model_config = ConfigDict(populate_by_name=True, extra="ignore")

    resume_text: str = Field(alias="resumeText")
    file_name: str = Field(default="resume.txt", alias="fileName")
    is_demo: bool = Field(default=False, alias="isDemo")
    target: JobTarget | None = None


class UploadResponse(BaseModel):
    file_name: str
    text: str
    char_count: int


class ScoreCategory(BaseModel):
    key: str
    label: str
    max: int
    points: int
    explanation: str = ""


class ResumeScoreOut(BaseModel):
    overall: int
    label: str
    categories: list[ScoreCategory]


class ScoreResult(BaseModel):
    file_name: str
    score: ResumeScoreOut
    candidate_name: str
    skills_count: int
    top_career: str | None = None
    top_career_score: int | None = None
    strengths: list[str]
    improvements: list[Improvement]


# --------------------------------------------------------------------------- #
# Analysis result
# --------------------------------------------------------------------------- #
class CandidateProfile(BaseModel):
    name: str
    headline: str | None = None
    education: list[str] = []
    experience: list[str] = []
    projects: list[str] = []
    certifications: list[str] = []
    achievements: list[str] = []


class SkillOut(BaseModel):
    name: str
    category: str
    evidence: str
    evidence_level: SkillEvidenceLevel
    source: str = "resume"


class ScoreCategory(BaseModel):
    key: ScoreCategoryKey
    label: str
    max: int
    points: int
    explanation: str = ""


class ResumeScore(BaseModel):
    overall: int
    label: str
    categories: list[ScoreCategory]


class CareerMatch(BaseModel):
    career: str
    match_score: int
    match_label: MatchLabel
    factors: dict[str, int]
    why: list[str]
    strongest_evidence: str
    missing_skills: list[str]
    similarity: float = 0.0


class SkillGap(BaseModel):
    skill: str
    priority: GapPriority
    why: str
    recommended_action: str


class JobSource(BaseModel):
    title: str
    url: str


class TargetJobFit(BaseModel):
    candidate_name: str
    company_name: str
    target_role: str
    company_overview: str
    role_requirements: list[str]
    open_positions: list[str] = []
    overall_match_score: int
    resume_quality_score: int
    competitiveness: Literal["Low", "Moderate", "Strong"]
    confidence_level: Literal["Low", "Moderate", "High"]
    matched_skills: list[str]
    missing_skills: list[str]
    partial_match_skills: list[str]
    strengths: list[str]
    weaknesses: list[str]
    recommendations: list[str]
    interview_questions: list[str]
    public_hiring_observations: list[str]
    sources: list[JobSource] = []
    disclaimer: str


class Improvement(BaseModel):
    title: str
    detail: str


class AnalysisResult(BaseModel):
    analysis_id: int | None = None
    file_name: str
    analyzed_at: str
    is_demo: bool
    engine: str
    candidate: CandidateProfile
    skills: list[SkillOut]
    score: ResumeScore
    strengths: list[str]
    improvements: list[Improvement]
    recommended_actions: list[str] = []
    career_matches: list[CareerMatch]
    skill_gaps: list[SkillGap]
    target_job_fit: TargetJobFit | None = None
    nlp: dict[str, object] = {}


# --------------------------------------------------------------------------- #
# Roadmap + future skills
# --------------------------------------------------------------------------- #
class RoadmapPhase(BaseModel):
    number: int
    title: str
    duration: str
    goal: str
    learn: list[str]
    build: list[str]
    outcome: str


class RoadmapResult(BaseModel):
    roadmap_id: int | None = None
    career: str
    timeframe: str
    readiness: int
    summary: str
    phases: list[RoadmapPhase]


class FutureSkillOut(BaseModel):
    name: str
    group: Literal["High Relevance", "Emerging", "Foundation"]
    summary: str
    why_it_matters: str
    how_it_strengthens: str


class FutureSkillsResult(BaseModel):
    report_id: int | None = None
    career: str
    overview: str
    skills: list[FutureSkillOut]


class CareerOut(BaseModel):
    name: str
    description: str
    core_skills: list[str]
    supporting_skills: list[str]
    soft_skills: list[str]
    education_paths: list[str]
    common_tools: list[str]
    beginner_skills: list[str]
    future_skills: list[str]


class FutureSkillCatalogOut(BaseModel):
    name: str
    summary: str


class HealthOut(BaseModel):
    status: str
    database: str
    nlp: dict[str, object]


class RoadmapRequest(BaseModel):
    model_config = ConfigDict(populate_by_name=True, extra="ignore")

    analysis_id: int | None = Field(default=None, alias="analysisId")
    analysis: AnalysisResult | None = None
    career: str = Field(min_length=1, max_length=160)


class FutureSkillsRequest(BaseModel):
    model_config = ConfigDict(populate_by_name=True, extra="ignore")

    analysis_id: int | None = Field(default=None, alias="analysisId")
    analysis: AnalysisResult | None = None
    career: str = Field(min_length=1, max_length=160)
