"""Roadmap and future-skills endpoints.

Both accept either an ``analysisId`` (preferred, reuses the stored report) or a
full inline ``analysis`` object so the frontend can chain requests without a
round-trip.
"""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import Analysis, FutureSkillsReport, Roadmap
from ..nlp.engine import make_future_skills, make_roadmap
from ..schemas import (
    AnalysisResult,
    FutureSkillsRequest,
    FutureSkillsResult,
    RoadmapRequest,
    RoadmapResult,
)

router = APIRouter(prefix="/api", tags=["plans"])


def _resolve_analysis(
    db: Session,
    analysis_id: int | None,
    inline: AnalysisResult | None,
) -> dict:
    if analysis_id is not None:
        record = db.get(Analysis, analysis_id)
        if record is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Analysis not found."
            )
        return record.payload
    if inline is not None:
        return inline.model_dump()
    raise HTTPException(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        detail="Provide either analysisId or analysis.",
    )


@router.post("/roadmap", response_model=RoadmapResult)
def create_roadmap(payload: RoadmapRequest, db: Session = Depends(get_db)) -> RoadmapResult:
    analysis = _resolve_analysis(db, payload.analysis_id, payload.analysis)
    result = make_roadmap(analysis, payload.career)

    record = Roadmap(
        analysis_id=payload.analysis_id or _latest_analysis_id(db, analysis),
        career=result["career"],
        payload=result,
    )
    db.add(record)
    db.commit()
    db.refresh(record)

    result["roadmap_id"] = record.id
    return RoadmapResult.model_validate(result)


@router.post("/future-skills", response_model=FutureSkillsResult)
def create_future_skills(
    payload: FutureSkillsRequest, db: Session = Depends(get_db)
) -> FutureSkillsResult:
    analysis = _resolve_analysis(db, payload.analysis_id, payload.analysis)
    result = make_future_skills(analysis, payload.career)

    record = FutureSkillsReport(
        analysis_id=payload.analysis_id or _latest_analysis_id(db, analysis),
        career=result["career"],
        payload=result,
    )
    db.add(record)
    db.commit()
    db.refresh(record)

    result["report_id"] = record.id
    return FutureSkillsResult.model_validate(result)


def _latest_analysis_id(db: Session, analysis: dict) -> int:
    """Best-effort link to the stored analysis row (0 when unknown)."""
    analysis_id = analysis.get("analysis_id")
    if isinstance(analysis_id, int):
        return analysis_id
    from sqlalchemy import select  # noqa: PLC0415

    latest = db.scalars(select(Analysis).order_by(Analysis.id.desc()).limit(1)).first()
    return latest.id if latest else 0
