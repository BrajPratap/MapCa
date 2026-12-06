"""Text pre-processing built on NLTK (with regex fallbacks).

Every public function works whether or not the NLTK corpus has been
downloaded, so the pipeline never hard-fails on a fresh machine.
"""

from __future__ import annotations

import re
from functools import lru_cache

from . import resources

_WORD_RE = re.compile(r"[A-Za-z][A-Za-z+#./-]*")
_SENT_SPLIT_RE = re.compile(r"(?<=[.!?])\s+|\n{2,}")
_WS_RE = re.compile(r"[ \t]+")


def _stopwords() -> set[str]:
    if not resources.ensure_nltk():
        return set()
    try:
        from nltk.corpus import stopwords  # noqa: PLC0415

        return set(stopwords.words("english"))
    except Exception:  # pragma: no cover
        return set()


@lru_cache(maxsize=1)
def stopwords_set() -> frozenset[str]:
    return frozenset(_stopwords())


def sentences(text: str) -> list[str]:
    """Split into sentences (NLTK punkt when available, regex otherwise)."""
    if not text.strip():
        return []
    if resources.ensure_nltk():
        try:
            from nltk.tokenize import sent_tokenize  # noqa: PLC0415

            return [s.strip() for s in sent_tokenize(text) if s.strip()]
        except Exception:  # pragma: no cover
            pass
    return [s.strip() for s in _SENT_SPLIT_RE.split(text) if s.strip()]


def word_tokens(text: str) -> list[str]:
    """Tokenise into words (NLTK when available, regex otherwise)."""
    if resources.ensure_nltk():
        try:
            from nltk.tokenize import word_tokenize  # noqa: PLC0415

            return [t for t in word_tokenize(text) if _WORD_RE.fullmatch(t)]
        except Exception:  # pragma: no cover
            pass
    return _WORD_RE.findall(text)


def lemma_tokens(text: str) -> list[str]:
    """Lower-cased, stop-word-filtered lemmas (WordNet when available)."""
    tokens = [t.lower() for t in word_tokens(text)]
    stops = stopwords_set()
    tokens = [t for t in tokens if t not in stops and len(t) > 1]
    if not resources.ensure_nltk():
        return tokens
    try:
        from nltk import pos_tag  # noqa: PLC0415
        from nltk.corpus import wordnet  # noqa: PLC0415
        from nltk.stem import WordNetLemmatizer  # noqa: PLC0415

        lemmatizer = WordNetLemmatizer()

        def to_wordnet(tag: str) -> str:
            if tag.startswith("J"):
                return wordnet.ADJ
            if tag.startswith("V"):
                return wordnet.VERB
            if tag.startswith("N"):
                return wordnet.NOUN
            if tag.startswith("R"):
                return wordnet.ADV
            return wordnet.NOUN

        tagged = pos_tag(tokens)
        return [lemmatizer.lemmatize(tok, to_wordnet(tag)) for tok, tag in tagged]
    except Exception:  # pragma: no cover
        return tokens


def normalize_whitespace(text: str) -> str:
    return _WS_RE.sub(" ", text).strip()


def normalized_text(text: str) -> str:
    """Lower-cased, whitespace-collapsed text used for keyword lookups."""
    return normalize_whitespace(text.lower().replace("\u2019", "'"))


def lemma_text(text: str) -> str:
    """Space-joined lemmas, used as a second matching surface."""
    return " ".join(lemma_tokens(text))


def keyword_set(text: str, limit: int | None = None) -> list[str]:
    """Rank content words by frequency (used for keyword extraction)."""
    counts: dict[str, int] = {}
    for token in lemma_tokens(text):
        counts[token] = counts.get(token, 0) + 1
    ranked = sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))
    words = [w for w, _ in ranked]
    return words[:limit] if limit else words


def parse(text: str):
    """Return a spaCy ``Doc`` (with .ents / .noun_chunks) or ``None``."""
    nlp = resources.get_spacy()
    if nlp is None:
        return None
    try:
        return nlp(text[:100_000])
    except Exception:  # pragma: no cover
        return None


def named_entities(text: str) -> dict[str, list[str]]:
    doc = parse(text)
    if doc is None:
        return {}
    grouped: dict[str, list[str]] = {}
    for ent in doc.ents:
        grouped.setdefault(ent.label_, [])
        if ent.text.strip() not in grouped[ent.label_]:
            grouped[ent.label_].append(ent.text.strip())
    return grouped
