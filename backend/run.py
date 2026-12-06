"""Development server entry point.

    python backend/run.py

Equivalent to:  uvicorn app.main:app --reload --port 8000
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

import uvicorn

# Make `app` importable when running `python backend/run.py` from the repo root.
sys.path.insert(0, str(Path(__file__).resolve().parent))

if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        host=os.environ.get("HOST", "127.0.0.1"),
        port=int(os.environ.get("PORT", "8000")),
        reload=os.environ.get("RELOAD", "1") not in {"0", "false", "False"},
        reload_dirs=[str(Path(__file__).resolve().parent / "app")],
    )
