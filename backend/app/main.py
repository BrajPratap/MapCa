"""MapCa AI - FastAPI application entry point.

Serves the JSON REST API under ``/api`` and the static HTML/CSS/JS frontend
from ``frontend/`` (mounted at the root).
"""

from __future__ import annotations

import logging
import threading
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

from . import seed as seed_module
from .config import CORS_ORIGINS, FRONTEND_DIR
from .nlp import resources
from .routers import analysis, meta, plans

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
log = logging.getLogger("mapca")


@asynccontextmanager
async def lifespan(_: FastAPI):
    seed_module.init_db()
    inserted = seed_module.run()
    log.info("Knowledge base ready (new: %s)", inserted)

    # Preload NLP models off the request path so the first analysis is fast.
    threading.Thread(target=resources.warm_up, name="nlp-warmup", daemon=True).start()
    yield


app = FastAPI(
    title="MapCa AI API",
    version="1.0.0",
    description=(
        "Resume analysis, career matching, learning roadmaps and future-skills "
        "insight, powered by a local NLP pipeline (NLTK, spaCy, scikit-learn, "
        "Sentence-Transformers)."
    ),
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(meta.router)
app.include_router(analysis.router)
app.include_router(plans.router)


@app.exception_handler(ValueError)
async def _value_error_handler(_request, exc: ValueError) -> JSONResponse:
    return JSONResponse(status_code=422, content={"detail": str(exc)})


# Static frontend last, so /api/* always wins.
if FRONTEND_DIR.exists():
    app.mount("/", StaticFiles(directory=str(FRONTEND_DIR), html=True), name="frontend")
