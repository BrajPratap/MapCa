"""Health, knowledge-base and demo endpoints."""

from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..database import get_db
from ..demo import DEMO_RESUME_NAME, DEMO_RESUME_TEXT
from ..models import Career, FutureSkill
from ..nlp.resources import status as nlp_status
from ..schemas import CareerOut, FutureSkillCatalogOut, HealthOut

router = APIRouter(prefix="/api", tags=["meta"])


@router.get("/health", response_model=HealthOut)
def health() -> HealthOut:
    return HealthOut(status="ok", database="connected", nlp=nlp_status())


@router.get("/careers", response_model=list[CareerOut])
def list_careers(db: Session = Depends(get_db)) -> list[CareerOut]:
    rows = db.scalars(select(Career).order_by(Career.name)).all()
    return [CareerOut.model_validate(row, from_attributes=True) for row in rows]


@router.get("/future-skills/catalog", response_model=list[FutureSkillCatalogOut])
def future_skill_catalog(db: Session = Depends(get_db)) -> list[FutureSkillCatalogOut]:
    rows = db.scalars(select(FutureSkill).order_by(FutureSkill.id)).all()
    return [FutureSkillCatalogOut.model_validate(row, from_attributes=True) for row in rows]


@router.get("/demo-resume")
def demo_resume() -> dict[str, object]:
    return {
        "file_name": DEMO_RESUME_NAME,
        "text": DEMO_RESUME_TEXT,
        "is_demo": True,
    }
