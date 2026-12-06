"""Fetch public company details and open positions from a company website.

Uses only the Python standard library (``urllib`` + ``html.parser``) so no extra
dependencies are required. All network access is best-effort: any failure simply
returns an empty result so the analysis pipeline can continue without it.
"""

from __future__ import annotations

import re
import ssl
from html.parser import HTMLParser
from typing import Any
from urllib.parse import urljoin, urlparse
from urllib.request import Request, urlopen

# Cap the amount of HTML we parse to keep the request bounded.
_MAX_BYTES = 512 * 1024
# Reasonable timeout so a slow site can't block the analysis pipeline.
_TIMEOUT = 12

_USER_AGENT = (
    "Mozilla/5.0 (compatible; MapCaAI/1.0; +https://mapca.ai)"
)

# Common career/job page path fragments, checked both as URL substrings and link text.
_CAREER_HINTS = (
    "career", "careers", "job", "jobs", "open-role", "open-roles",
    "open-position", "open-positions", "join", "join-us", "opportunity",
    "opportunities", "vacancy", "vacancies", "hiring", "work-with-us",
)


class _TextExtractor(HTMLParser):
    """Collect visible text and <a href> links from an HTML document."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self._text: list[str] = []
        self.links: list[tuple[str, str]] = []  # (href, text)
        self._skip = 0
        self._href: str | None = None

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag in {"script", "style", "noscript", "svg"}:
            self._skip += 1
            return
        if tag == "a":
            href = next((v for k, v in attrs if k == "href"), None)
            self._href = href or None

    def handle_endtag(self, tag: str) -> None:
        if tag in {"script", "style", "noscript", "svg"} and self._skip:
            self._skip -= 1
        if tag == "a":
            self._href = None

    def handle_data(self, data: str) -> None:
        if self._skip:
            return
        text = data.strip()
        if not text:
            return
        self._text.append(text)
        if self._href is not None:
            self.links.append((self._href, text))

    def get_text(self) -> str:
        return " ".join(self._text)


def _fetch(url: str) -> str | None:
    """Fetch a URL and return the decoded body, or ``None`` on failure."""
    try:
        req = Request(url, headers={"User-Agent": _USER_AGENT})
        # Ignore certificate errors for corporate intranet / self-signed sites.
        ctx = ssl.create_default_context()
        ctx.check_hostname = False
        ctx.verify_mode = ssl.CERT_NONE
        with urlopen(req, timeout=_TIMEOUT, context=ctx) as resp:  # noqa: S310
            if resp.status != 200:
                return None
            raw = resp.read(_MAX_BYTES)
            charset = resp.headers.get_content_charset() or "utf-8"
            return raw.decode(charset, errors="replace")
    except Exception:
        return None


def _parse(html: str) -> tuple[str, list[tuple[str, str]]]:
    parser = _TextExtractor()
    try:
        parser.feed(html)
    except Exception:
        pass
    return parser.get_text(), parser.links


def _looks_like_career_url(href: str) -> bool:
    return any(h in href.lower() for h in _CAREER_HINTS)


def _looks_like_career_text(text: str) -> bool:
    low = text.lower().strip()
    return any(h in low for h in _CAREER_HINTS)


def _extract_job_titles(text: str) -> list[str]:
    """Pull plausible job titles from a careers page.

    This is intentionally simple and language-agnostic: it looks for short
    capitalised phrases that look like role titles. Results are de-duplicated
    and capped.
    """
    # Split the visible text into lines/candidates.
    lines = [l.strip() for l in re.split(r"[\n\r]+", text) if l.strip()]
    titles: list[str] = []
    for line in lines:
        # Candidate titles are short, contain mostly letters, and aren't full sentences.
        if 3 <= len(line) <= 80 and line.count(" ") <= 8:
            letters = sum(c.isalpha() for c in line)
            if letters / max(len(line), 1) < 0.6:
                continue
            # Skip things that look like navigation or boilerplate.
            if any(skip in line.lower() for skip in ("sign in", "sign up", "log in", "cookie", "privacy")):
                continue
            titles.append(line)
    # De-duplicate while preserving order.
    seen: set[str] = set()
    unique: list[str] = []
    for t in titles:
        key = t.lower()
        if key not in seen:
            seen.add(key)
            unique.append(t)
    return unique[:12]


def fetch_company_info(website: str, role_hint: str = "") -> dict[str, Any]:
    """Fetch a company's homepage and (if reachable) careers page.

    Returns a dict with:
      - ``overview``: a short snippet of the company's homepage text.
      - ``open_positions``: list of plausible open job titles found.
      - ``career_url``: the careers page URL that was fetched (or the homepage).
      - ``sources``: list of {title, url} entries that were actually accessed.
      - ``fetched``: whether any network call succeeded.
    """
    result: dict[str, Any] = {
        "overview": "",
        "open_positions": [],
        "career_url": website,
        "sources": [],
        "fetched": False,
    }

    website = (website or "").strip()
    if not website:
        return result
    parsed = urlparse(website)
    if parsed.scheme not in {"http", "https"}:
        # Default to https if the user forgot the scheme.
        website = "https://" + website
        parsed = urlparse(website)
    if not parsed.netloc:
        return result

    # 1. Fetch the homepage.
    home_html = _fetch(website)
    if home_html is None:
        return result

    result["fetched"] = True
    result["sources"].append({"title": "Company homepage", "url": website})

    home_text, links = _parse(home_html)
    result["overview"] = _summarise(home_text, 320)

    # 2. Find a careers page.
    career_url = _find_career_page(website, links)
    if not career_url:
        # Try common paths directly.
        for path in ("/careers", "/jobs", "/open-positions", "/join-us"):
            candidate = urljoin(website, path)
            if _fetch(candidate) is not None:
                career_url = candidate
                break

    if career_url:
        career_html = _fetch(career_url)
        if career_html is not None:
            result["career_url"] = career_url
            result["sources"].append({"title": "Careers / jobs page", "url": career_url})
            career_text, _ = _parse(career_html)
            result["open_positions"] = _extract_job_titles(career_text)

            # If the user gave a role hint, surface matching positions first.
            if role_hint:
                hint = role_hint.lower()
                result["open_positions"].sort(
                    key=lambda t: 0 if hint in t.lower() else 1
                )

    return result


def _find_career_page(base_url: str, links: list[tuple[str, str]]) -> str | None:
    # Prefer links whose text clearly mentions careers/jobs.
    for href, text in links:
        if not href or href.startswith(("#", "mailto:", "tel:")):
            continue
        if _looks_like_career_text(text) or _looks_like_career_url(href):
            return urljoin(base_url, href)
    return None


def _summarise(text: str, max_chars: int) -> str:
    """Return the first meaningful sentences, capped to ``max_chars``."""
    text = re.sub(r"\s+", " ", text).strip()
    if len(text) <= max_chars:
        return text
    # Cut at the last sentence boundary before the limit.
    cut = text[:max_chars]
    last_dot = max(cut.rfind(". "), cut.rfind("! "), cut.rfind("? "))
    if last_dot > max_chars // 2:
        return cut[: last_dot + 1].strip()
    return cut.rsplit(" ", 1)[0].strip() + "…"
