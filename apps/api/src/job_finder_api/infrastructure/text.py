import re
import unicodedata
from html import unescape
from html.parser import HTMLParser
from typing import Final

from job_finder_api.domain.jobs import WorkMode

WHITESPACE_PATTERN: Final = re.compile(r"\s+")
REMOTE_TERMS: Final = ("remote", "remoto", "home office", "anywhere")
HYBRID_TERMS: Final = ("hybrid", "hibrido", "híbrido")
ON_SITE_TERMS: Final = ("on-site", "on site", "onsite", "presencial")


class _TextExtractor(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.parts: list[str] = []
        self._ignored_depth = 0

    def handle_starttag(
        self, tag: str, attrs: list[tuple[str, str | None]]
    ) -> None:
        if tag in {"script", "style"}:
            self._ignored_depth += 1

    def handle_endtag(self, tag: str) -> None:
        if tag in {"script", "style"} and self._ignored_depth:
            self._ignored_depth -= 1

    def handle_data(self, data: str) -> None:
        if not self._ignored_depth:
            self.parts.append(data)


def html_to_text(value: str) -> str:
    extractor = _TextExtractor()
    extractor.feed(unescape(value))
    return WHITESPACE_PATTERN.sub(" ", " ".join(extractor.parts)).strip()


def normalized_text(value: str) -> str:
    decomposed = unicodedata.normalize("NFKD", value.casefold())
    without_accents = "".join(
        character for character in decomposed if not unicodedata.combining(character)
    )
    return WHITESPACE_PATTERN.sub(" ", without_accents).strip()


def infer_work_mode(explicit_value: str | None, text: str) -> WorkMode:
    candidate = normalized_text(" ".join(part for part in (explicit_value, text) if part))
    if any(term in candidate for term in HYBRID_TERMS):
        return WorkMode.HYBRID
    if any(term in candidate for term in REMOTE_TERMS):
        return WorkMode.REMOTE
    if any(term in candidate for term in ON_SITE_TERMS):
        return WorkMode.ON_SITE
    return WorkMode.UNSPECIFIED
