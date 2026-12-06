"""Extract plain text from uploaded resume files (PDF / DOCX / TXT)."""

from __future__ import annotations

import io
from pathlib import Path

from .config import MAX_UPLOAD_BYTES

SUPPORTED_SUFFIXES = {".pdf", ".docx", ".doc", ".txt", ".md", ".rtf"}


class ExtractionError(ValueError):
    """Raised when a file cannot be parsed into text."""


def _extract_pdf(data: bytes) -> str:
    try:
        from pypdf import PdfReader  # noqa: PLC0415
    except Exception as exc:  # pragma: no cover
        raise ExtractionError("PDF support is unavailable (install pypdf).") from exc

    reader = PdfReader(io.BytesIO(data))
    pages = [(page.extract_text() or "") for page in reader.pages]
    return "\n".join(pages)


def _extract_docx(data: bytes) -> str:
    try:
        import docx  # noqa: PLC0415
    except Exception as exc:  # pragma: no cover
        raise ExtractionError("DOCX support is unavailable (install python-docx).") from exc

    document = docx.Document(io.BytesIO(data))
    parts = [p.text for p in document.paragraphs]
    for table in document.tables:
        for row in table.rows:
            parts.append(" | ".join(cell.text for cell in row.cells))
    return "\n".join(parts)


def _extract_text(data: bytes) -> str:
    for encoding in ("utf-8", "utf-16", "latin-1"):
        try:
            return data.decode(encoding)
        except UnicodeDecodeError:
            continue
    return data.decode("utf-8", errors="ignore")


def extract_text(file_name: str, data: bytes) -> str:
    if len(data) > MAX_UPLOAD_BYTES:
        raise ExtractionError("File is larger than the 8 MB limit.")

    suffix = Path(file_name).suffix.lower()
    if suffix == ".pdf":
        text = _extract_pdf(data)
    elif suffix in {".docx", ".doc"}:
        text = _extract_docx(data)
    elif suffix in {".txt", ".md", ".rtf"}:
        text = _extract_text(data)
    else:
        # Unknown extension: try PDF magic bytes, then treat as plain text.
        if data[:4] == b"%PDF":
            text = _extract_pdf(data)
        else:
            text = _extract_text(data)

    text = text.replace("\r\n", "\n").strip()
    if len(text) < 50:
        raise ExtractionError(
            "Could not read enough text from this file. If it is a scanned PDF, "
            "please paste the text instead."
        )
    return text
