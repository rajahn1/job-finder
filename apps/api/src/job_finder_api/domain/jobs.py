from datetime import datetime
from enum import StrEnum
from typing import Final, Protocol

from pydantic import BaseModel, ConfigDict, Field, HttpUrl, field_validator

from job_finder_api.domain.catalog import Technology, TechnologyId

DEFAULT_COUNTRY: Final = "Brasil"
MAX_RESULTS: Final = 20
MAX_TECHNOLOGIES: Final = 4


class WorkMode(StrEnum):
    REMOTE = "remote"
    HYBRID = "hybrid"
    ON_SITE = "on-site"
    UNSPECIFIED = "unspecified"


class SourceState(StrEnum):
    OK = "ok"
    ERROR = "error"
    TIMEOUT = "timeout"


class SearchQuery(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    technologies: list[TechnologyId] = Field(min_length=1, max_length=MAX_TECHNOLOGIES)
    country: str = Field(default=DEFAULT_COUNTRY, min_length=2, max_length=80)

    @field_validator("technologies")
    @classmethod
    def require_unique_technologies(cls, technologies: list[TechnologyId]) -> list[TechnologyId]:
        if len(set(technologies)) != len(technologies):
            raise ValueError("Selecione tecnologias diferentes.")
        return technologies


class Job(BaseModel):
    model_config = ConfigDict(frozen=True, str_strip_whitespace=True)

    id: str
    source: str
    source_id: str
    title: str
    company: str
    location: str
    country: str | None = None
    work_mode: WorkMode = WorkMode.UNSPECIFIED
    description: str = ""
    apply_url: HttpUrl
    published_at: datetime | None = None

    @property
    def searchable_text(self) -> str:
        return " ".join((self.title, self.description)).casefold()


class SourceStatus(BaseModel):
    model_config = ConfigDict(frozen=True)

    source: str
    status: "SourceState"
    jobs_found: int = 0
    message: str | None = None


class SearchResponse(BaseModel):
    jobs: list[Job]
    sources: list[SourceStatus]
    technologies: list[Technology]
    duration_ms: int


class SourceSearchResult(BaseModel):
    model_config = ConfigDict(frozen=True)

    source: str
    jobs: list[Job]


class JobSource(Protocol):
    name: str

    async def search(self, query: SearchQuery) -> SourceSearchResult: ...


class JobRepository(Protocol):
    def add_all(self, jobs: list[Job]) -> None: ...

    def latest(self, limit: int) -> list[Job]: ...

    def close(self) -> None: ...


class SourceError(RuntimeError):
    def __init__(self, source: str, message: str) -> None:
        super().__init__(message)
        self.source = source
        self.message = message
