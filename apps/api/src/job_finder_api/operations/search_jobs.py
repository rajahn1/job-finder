import asyncio
import re
from collections.abc import Callable
from time import monotonic
from typing import Final

from job_finder_api.domain.catalog import TECHNOLOGY_BY_ID
from job_finder_api.domain.jobs import (
    MAX_RESULTS,
    Job,
    JobRepository,
    JobSource,
    SearchQuery,
    SearchResponse,
    SourceError,
    SourceState,
    SourceStatus,
)
from job_finder_api.infrastructure.text import normalized_text

SEARCH_TIMEOUT_SECONDS: Final = 20.0
RepositoryFactory = Callable[[], JobRepository]


async def search_jobs(
    query: SearchQuery,
    sources: tuple[JobSource, ...],
    repository_factory: RepositoryFactory,
) -> SearchResponse:
    started_at = monotonic()
    tasks = {asyncio.create_task(source.search(query)): source.name for source in sources}
    done, pending = await asyncio.wait(tasks, timeout=SEARCH_TIMEOUT_SECONDS)
    for task in pending:
        task.cancel()
    if pending:
        await asyncio.gather(*pending, return_exceptions=True)

    collected: list[Job] = []
    statuses = [
        SourceStatus(
            source=tasks[task],
            status=SourceState.TIMEOUT,
            message="A fonte ultrapassou o limite de 20 segundos.",
        )
        for task in pending
    ]
    for task in done:
        try:
            source_result = task.result()
        except SourceError as error:
            statuses.append(
                SourceStatus(source=error.source, status=SourceState.ERROR, message=error.message)
            )
            continue
        collected.extend(source_result.jobs)
        statuses.append(
            SourceStatus(
                source=source_result.source,
                status=SourceState.OK,
                jobs_found=len(source_result.jobs),
            )
        )

    matching_jobs = [job for job in collected if _matches(job, query)]
    repository = repository_factory()
    try:
        repository.add_all(matching_jobs)
        jobs = repository.latest(MAX_RESULTS)
    finally:
        repository.close()

    technologies = [TECHNOLOGY_BY_ID[technology_id] for technology_id in query.technologies]
    return SearchResponse(
        jobs=jobs,
        sources=sorted(statuses, key=lambda status: status.source),
        technologies=technologies,
        duration_ms=round((monotonic() - started_at) * 1000),
    )


def _matches(job: Job, query: SearchQuery) -> bool:
    searchable_text = normalized_text(job.searchable_text)
    matches_technologies = all(
        any(
            _contains_alias(searchable_text, alias)
            for alias in TECHNOLOGY_BY_ID[technology].aliases
        )
        for technology in query.technologies
    )
    if not matches_technologies:
        return False
    return _matches_country(job, query.country)


def _matches_country(job: Job, country: str) -> bool:
    expected = normalized_text(country)
    location_text = normalized_text(" ".join(part for part in (job.country, job.location) if part))
    if expected in {"brasil", "brazil"}:
        return any(alias in location_text for alias in ("brasil", "brazil"))
    return expected in location_text


def _contains_alias(searchable_text: str, alias: str) -> bool:
    normalized_alias = normalized_text(alias)
    return re.search(rf"(?<!\w){re.escape(normalized_alias)}(?!\w)", searchable_text) is not None
