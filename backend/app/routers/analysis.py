"""Resume upload + analysis endpoints."""

from __future__ import annotations

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from ..config import MAX_RESUME_CHARS
from ..database import get_db
from ..extract import ExtractionError, extract_text
from ..models import Analysis, Resume
from ..nlp.engine import analyze_resume
from ..schemas import (
    AnalysisResult,
    AnalyzeRequest,
    ScoreResult,
    UploadResponse,
)

router = APIRouter(prefix="/api/resumes", tags=["analysis"])


@router.post("/upload", response_model=UploadResponse)
async def upload_resume(file: UploadFile = File(...)) -> UploadResponse:
    """Parse an uploaded PDF/DOCX/TXT into plain text (no analysis yet)."""
    data = await file.read()
    try:
        text = extract_text(file.filename or "resume.txt", data)
    except ExtractionError as exc:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc)) from exc

    return UploadResponse(file_name=file.filename or "resume.txt", text=text, char_count=len(text))


@router.post("/score", response_model=ScoreResult)
def score_only(payload: AnalyzeRequest) -> ScoreResult:
    """Run just the scoring framework — no database write, returns fast."""
    text = (payload.resume_text or "").strip()
    if not text:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Please provide some resume text to score.",
        )
    if len(text) > MAX_RESUME_CHARS:
        text = text[:MAX_RESUME_CHARS]

    target = payload.target.model_dump() if payload.target else None
    result = analyze_resume(
        resume_text=text,
        file_name=payload.file_name or "resume.txt",
        is_demo=payload.is_demo,
        target=target,
    )

    top = (result.get("career_matches") or [{}])[0]
    return ScoreResult(
        file_name=result["file_name"],
        score=result["score"],
        candidate_name=(result.get("candidate") or {}).get("name") or "Candidate",
        skills_count=len(result.get("skills") or []),
        top_career=top.get("career") or None,
        top_career_score=top.get("match_score"),
        strengths=result.get("strengths") or [],
        improvements=result.get("improvements") or [],
    )


@router.post("/analyze", response_model=AnalysisResult)
def analyze(payload: AnalyzeRequest, db: Session = Depends(get_db)) -> AnalysisResult:
    text = (payload.resume_text or "").strip()
    if not text:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Please provide some resume text or upload a file.",
        )
    if len(text) > MAX_RESUME_CHARS:
        text = text[:MAX_RESUME_CHARS]

    target = payload.target.model_dump() if payload.target else None

    result = analyze_resume(
        resume_text=text,
        file_name=payload.file_name or "resume.txt",
        is_demo=payload.is_demo,
        target=target,
    )

    resume = Resume(file_name=result["file_name"], raw_text=text, is_demo=payload.is_demo)
    db.add(resume)
    db.flush()

    record = Analysis(
        resume_id=resume.id,
        overall_score=result["score"]["overall"],
        payload=result,
    )
    db.add(record)
    db.commit()
    db.refresh(record)

    result["analysis_id"] = record.id
    return AnalysisResult.model_validate(result)


@router.get("/analysis/{analysis_id}", response_model=AnalysisResult)
def get_analysis(analysis_id: int, db: Session = Depends(get_db)) -> AnalysisResult:
    record = db.get(Analysis, analysis_id)
    if record is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Analysis not found.")
    return AnalysisResult.model_validate({**record.payload, "analysis_id": record.id})
