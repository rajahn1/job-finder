from datetime import datetime
from typing import Final, cast

import httpx
from pydantic import BaseModel, Field, HttpUrl, TypeAdapter

from job_finder_api.domain.catalog import TECHNOLOGY_BY_ID
from job_finder_api.domain.jobs import (
    Job,
    SearchQuery,
    SourceError,
    SourceSearchResult,
)
from job_finder_api.infrastructure.text import html_to_text, infer_work_mode

GUPY_SOURCE: Final = "Gupy"
GREENHOUSE_SOURCE: Final = "Greenhouse"
LEVER_SOURCE: Final = "Lever"
GUPY_URL: Final = "https://employability-portal.gupy.io/api/v1/jobs"
GREENHOUSE_URL: Final = "https://boards-api.greenhouse.io/v1/boards/{board}/jobs"
LEVER_URL: Final = "https://api.lever.co/v0/postings/{site}"
SOURCE_FETCH_LIMIT: Final = 40
LEVER_PAYLOAD_ADAPTER: Final = TypeAdapter(list[dict[str, object]])


class _GupyPayload(BaseModel):
    data: list[dict[str, object]] = Field(default_factory=list)


class _GreenhousePayload(BaseModel):
    jobs: list[dict[str, object]] = Field(default_factory=list)


class GupySource:
    name = GUPY_SOURCE

    def __init__(self, client: httpx.AsyncClient) -> None:
        self._client = client

    async def search(self, query: SearchQuery) -> SourceSearchResult:
        search_term = " ".join(
            TECHNOLOGY_BY_ID[technology].label for technology in query.technologies
        )
        try:
            response = await self._client.get(
                GUPY_URL,
                params={
                    "jobName": search_term,
                    "country": query.country,
                    "offset": 0,
                    "limit": SOURCE_FETCH_LIMIT,
                },
            )
            response.raise_for_status()
            payload = _GupyPayload.model_validate(cast(object, response.json()))
        except (httpx.HTTPError, ValueError) as error:
            raise SourceError(self.name, "A Gupy não respondeu corretamente.") from error

        return SourceSearchResult(
            source=self.name,
            jobs=[job for record in payload.data if (job := _gupy_job(record)) is not None],
        )


class GreenhouseSource:
    name = GREENHOUSE_SOURCE

    def __init__(self, client: httpx.AsyncClient, boards: tuple[str, ...]) -> None:
        self._client = client
        self._boards = boards

    async def search(self, query: SearchQuery) -> SourceSearchResult:
        jobs: list[Job] = []
        for board in self._boards:
            try:
                response = await self._client.get(
                    GREENHOUSE_URL.format(board=board),
                    params={"content": "true"},
                )
                response.raise_for_status()
                payload = _GreenhousePayload.model_validate(cast(object, response.json()))
            except (httpx.HTTPError, ValueError) as error:
                message = f"O quadro {board} não respondeu corretamente."
                raise SourceError(self.name, message) from error
            jobs.extend(
                job
                for record in payload.jobs
                if (job := _greenhouse_job(record, board)) is not None
            )
        return SourceSearchResult(source=self.name, jobs=jobs)


class LeverSource:
    name = LEVER_SOURCE

    def __init__(self, client: httpx.AsyncClient, sites: tuple[str, ...]) -> None:
        self._client = client
        self._sites = sites

    async def search(self, query: SearchQuery) -> SourceSearchResult:
        jobs: list[Job] = []
        for site in self._sites:
            try:
                response = await self._client.get(
                    LEVER_URL.format(site=site),
                    params={"mode": "json", "limit": SOURCE_FETCH_LIMIT},
                )
                response.raise_for_status()
                payload = LEVER_PAYLOAD_ADAPTER.validate_python(cast(object, response.json()))
            except (httpx.HTTPError, ValueError) as error:
                message = f"O quadro {site} não respondeu corretamente."
                raise SourceError(self.name, message) from error
            jobs.extend(job for record in payload if (job := _lever_job(record, site)) is not None)
        return SourceSearchResult(source=self.name, jobs=jobs)


def _gupy_job(record: dict[str, object]) -> Job | None:
    source_id = _string(record.get("id"))
    title = _string(record.get("name"))
    apply_url = _string(record.get("jobUrl") or record.get("url"))
    if not source_id or not title or not apply_url:
        return None
    description = html_to_text(_string(record.get("description")))
    location = _location(record.get("city"), record.get("state"), record.get("country"))
    return Job(
        id=f"gupy-{source_id}",
        source=GUPY_SOURCE,
        source_id=source_id,
        title=title,
        company=_string(record.get("careerPageName")) or "Empresa via Gupy",
        location=location or "Local não informado",
        country=_string(record.get("country")) or None,
        work_mode=infer_work_mode(
            _string(record.get("workplaceType")),
            f"{location} {description}",
        ),
        description=description,
        apply_url=_http_url(apply_url),
        published_at=_datetime(record.get("publishedDate")),
    )


def _greenhouse_job(record: dict[str, object], board: str) -> Job | None:
    source_id = _string(record.get("id"))
    title = _string(record.get("title"))
    apply_url = _string(record.get("absolute_url"))
    if not source_id or not title or not apply_url:
        return None
    location_record = _string_dict(record.get("location"))
    location = _string(location_record.get("name")) if location_record else ""
    description = html_to_text(_string(record.get("content")))
    return Job(
        id=f"greenhouse-{source_id}",
        source=GREENHOUSE_SOURCE,
        source_id=source_id,
        title=title,
        company=board.replace("-", " ").title(),
        location=location or "Local não informado",
        work_mode=infer_work_mode(None, f"{location} {description}"),
        description=description,
        apply_url=_http_url(apply_url),
        published_at=_datetime(record.get("updated_at")),
    )


def _lever_job(record: dict[str, object], site: str) -> Job | None:
    source_id = _string(record.get("id"))
    title = _string(record.get("text"))
    apply_url = _string(record.get("hostedUrl") or record.get("applyUrl"))
    if not source_id or not title or not apply_url:
        return None
    categories = _string_dict(record.get("categories"))
    location = _string(categories.get("location")) if categories else ""
    description = _string(record.get("descriptionPlain"))
    return Job(
        id=f"lever-{source_id}",
        source=LEVER_SOURCE,
        source_id=source_id,
        title=title,
        company=site.replace("-", " ").title(),
        location=location or "Local não informado",
        country=_string(record.get("country")) or None,
        work_mode=infer_work_mode(
            _string(record.get("workplaceType")),
            f"{location} {description}",
        ),
        description=description,
        apply_url=_http_url(apply_url),
        published_at=None,
    )


def _string(value: object) -> str:
    return str(value).strip() if value is not None else ""


def _http_url(value: str) -> HttpUrl:
    return HttpUrl(value)


def _location(*parts: object) -> str:
    return ", ".join(dict.fromkeys(part for part in map(_string, parts) if part))


def _datetime(value: object) -> datetime | None:
    raw_value = _string(value)
    if not raw_value:
        return None
    try:
        return datetime.fromisoformat(raw_value.replace("Z", "+00:00"))
    except ValueError:
        return None


def _string_dict(value: object) -> dict[str, object] | None:
    if not isinstance(value, dict):
        return None
    return {str(key): item for key, item in value.items()}


def configured_names(value: str) -> tuple[str, ...]:
    return tuple(name.strip() for name in value.split(",") if name.strip())
