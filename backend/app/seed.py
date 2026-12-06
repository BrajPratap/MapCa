"""Seed the database with the curated knowledge base (idempotent)."""

from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from .database import Base, SessionLocal, engine
from .knowledge import CAREER_DATASET, FUTURE_SKILLS_CATALOG
from .models import Career, FutureSkill


def init_db() -> None:
    Base.metadata.create_all(bind=engine)


def seed(db: Session) -> dict[str, int]:
    careers_added = 0
    skills_added = 0

    for entry in CAREER_DATASET:
        exists = db.scalar(select(Career).where(Career.name == entry["name"]))
        if exists:
            for field, value in entry.items():
                setattr(exists, field, value)
            continue
        db.add(Career(**entry))
        careers_added += 1

    for entry in FUTURE_SKILLS_CATALOG:
        exists = db.scalar(select(FutureSkill).where(FutureSkill.name == entry["name"]))
        if exists:
            exists.summary = entry["summary"]
            continue
        db.add(FutureSkill(**entry))
        skills_added += 1

    db.commit()
    return {"careers": careers_added, "future_skills": skills_added}


def run() -> dict[str, int]:
    init_db()
    db = SessionLocal()
    try:
        return seed(db)
    finally:
        db.close()


if __name__ == "__main__":  # pragma: no cover
    print("Seeded:", run())
