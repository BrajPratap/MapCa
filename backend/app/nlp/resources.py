"""Lazy loading of NLP resources.

spaCy, NLTK corpora and Sentence-Transformers models are all heavyweight and
some of them need a one-off download. Everything here is therefore *lazy* and
*fail-soft*: if a resource is unavailable the rest of the pipeline keeps
working with a simpler implementation.
"""

from __future__ import annotations

import logging
import threading

from ..config import EMBEDDINGS_ENABLED, EMBEDDING_MODEL, SPACY_MODEL

log = logging.getLogger("mapca.nlp")

_lock = threading.Lock()
_state: dict[str, bool] = {"nltk": False, "spacy": False, "embeddings": False}
_errors: dict[str, str] = {}

_spacy_pipeline = None
_spacy_loaded = False
_embedder = None
_embedder_loaded = False

_NLTK_PACKAGES = [
    ("punkt", "tokenizers/punkt"),
    ("punkt_tab", "tokenizers/punkt_tab"),
    ("stopwords", "corpora/stopwords"),
    ("wordnet", "corpora/wordnet"),
    ("omw-1.4", "corpora/omw-1.4"),
    ("averaged_perceptron_tagger", "taggers/averaged_perceptron_tagger"),
    ("averaged_perceptron_tagger_eng", "taggers/averaged_perceptron_tagger_eng"),
]


def ensure_nltk() -> bool:
    """Download (once) and verify the NLTK corpora we rely on."""
    global _state
    if _state["nltk"]:
        return True
    with _lock:
        if _state["nltk"]:
            return True
        try:
            import nltk  # noqa: PLC0415

            for pkg, path in _NLTK_PACKAGES:
                try:
                    nltk.data.find(path)
                except LookupError:
                    log.info("downloading NLTK resource: %s", pkg)
                    nltk.download(pkg, quiet=True)
            _state["nltk"] = True
        except Exception as exc:  # pragma: no cover - environment dependent
            _errors["nltk"] = str(exc)
            log.warning("NLTK unavailable: %s", exc)
        return _state["nltk"]


def get_spacy():
    """Return a loaded spaCy pipeline, or ``None`` when unavailable."""
    global _spacy_pipeline, _spacy_loaded
    if _spacy_loaded:
        return _spacy_pipeline
    with _lock:
        if _spacy_loaded:
            return _spacy_pipeline
        try:
            import spacy  # noqa: PLC0415

            _spacy_pipeline = spacy.load(SPACY_MODEL)
            _state["spacy"] = True
            log.info("spaCy model loaded: %s", SPACY_MODEL)
        except Exception as exc:  # pragma: no cover - environment dependent
            _errors["spacy"] = str(exc)
            log.warning("spaCy unavailable (%s): %s", SPACY_MODEL, exc)
            _spacy_pipeline = None
        _spacy_loaded = True
        return _spacy_pipeline


def get_embedder():
    """Return a Sentence-Transformers model, or ``None`` when unavailable."""
    global _embedder, _embedder_loaded
    if not EMBEDDINGS_ENABLED:
        return None
    if _embedder_loaded:
        return _embedder
    with _lock:
        if _embedder_loaded:
            return _embedder
        try:
            from sentence_transformers import SentenceTransformer  # noqa: PLC0415

            _embedder = SentenceTransformer(EMBEDDING_MODEL)
            _state["embeddings"] = True
            log.info("embedding model loaded: %s", EMBEDDING_MODEL)
        except Exception as exc:  # pragma: no cover - environment dependent
            _errors["embeddings"] = str(exc)
            log.warning("sentence-transformers unavailable: %s", exc)
            _embedder = None
        _embedder_loaded = True
        return _embedder


def status() -> dict[str, object]:
    """Summarise which NLP backends are active (used by /api/health)."""
    return {
        "nltk": _state["nltk"],
        "spacy": _state["spacy"],
        "spacy_model": SPACY_MODEL if _state["spacy"] else None,
        "embeddings": _state["embeddings"],
        "embedding_model": EMBEDDING_MODEL if _state["embeddings"] else None,
        "sklearn": _sklearn_available(),
        "errors": _errors,
    }


def _sklearn_available() -> bool:
    try:
        import sklearn  # noqa: F401, PLC0415

        return True
    except Exception:  # pragma: no cover
        return False


def warm_up() -> None:
    """Best-effort preload; safe to call from a background thread at startup."""
    ensure_nltk()
    get_spacy()
    # Embeddings are the slowest (model download); only preload when enabled.
    if EMBEDDINGS_ENABLED:
        get_embedder()
