"""Application settings, resolved from environment variables with sane defaults."""

from __future__ import annotations

import os
from pathlib import Path

# MapCa/  (repo root)
BASE_DIR = Path(__file__).resolve().parents[2]
BACKEND_DIR = BASE_DIR / "backend"
FRONTEND_DIR = BASE_DIR / "frontend"
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)


def _load_dotenv() -> None:
    """Load KEY=VALUE pairs from ``.env`` into os.environ (stdlib only).

    Existing environment variables always win, so real deployment vars are
    never overridden by the file. No external dependency required.
    """
    env_file = BASE_DIR / ".env"
    if not env_file.exists():
        return
    for raw in env_file.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        if key and key not in os.environ:
            os.environ[key] = value


_load_dotenv()

# --- Database --------------------------------------------------------------
# SQLite by default. Point DATABASE_URL at MySQL to switch, e.g.
#   DATABASE_URL=mysql+pymysql://user:pass@localhost:3306/mapca
DATABASE_URL = os.environ.get(
    "DATABASE_URL",
    f"sqlite:///{(DATA_DIR / 'mapca.db').as_posix()}",
)

# --- NLP -------------------------------------------------------------------
# spaCy pipeline used for tokenisation, lemmatisation and named entities.
SPACY_MODEL = os.environ.get("MAPCA_SPACY_MODEL", "en_core_web_sm")

# Sentence-Transformers model used for semantic skill similarity.
EMBEDDING_MODEL = os.environ.get(
    "MAPCA_EMBEDDING_MODEL",
    "sentence-transformers/all-MiniLM-L6-v2",
)

# Allow disabling the (slow, model-downloading) embedding layer explicitly.
EMBEDDINGS_ENABLED = os.environ.get("MAPCA_EMBEDDINGS", "1").lower() not in {
    "0",
    "false",
    "no",
    "off",
}

# Validate uploaded resume text server-side.
MIN_RESUME_CHARS = 0
MAX_RESUME_CHARS = 80_000
MAX_UPLOAD_BYTES = 10 * 1024 * 1024  # 10 MB

# --- AI layer (optional) ---------------------------------------------------
# Google Gemini powers the optional intelligent-analysis layer. When no key is
# set the app simply runs with the local NLP pipeline only.
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "").strip()
GEMINI_MODEL = os.environ.get("GEMINI_MODEL", "gemini-2.0-flash").strip()
GEMINI_ENABLED = bool(GEMINI_API_KEY)

# Online company / job research (optional). Uses a search provider when
# configured; otherwise falls back to fetching the company's own site.
SEARCH_API_KEY = os.environ.get("MAPCA_SEARCH_API_KEY", "").strip()
SEARCH_ENGINE_ID = os.environ.get("MAPCA_SEARCH_ENGINE_ID", "").strip()

# Whether to persist the original uploaded file alongside the extracted text.
KEEP_ORIGINAL_UPLOADS = os.environ.get("MAPCA_KEEP_UPLOADS", "1").lower() not in {
    "0",
    "false",
    "no",
    "off",
}
UPLOADS_DIR = DATA_DIR / "uploads"
UPLOADS_DIR.mkdir(parents=True, exist_ok=True)

CORS_ORIGINS = [
    origin.strip()
    for origin in os.environ.get("MAPCA_CORS_ORIGINS", "*").split(",")
    if origin.strip()
]
