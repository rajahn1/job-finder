from datetime import UTC, datetime, timedelta

from pydantic import HttpUrl

from job_finder_api.domain.jobs import Job, SearchQuery, SourceSearchResult, WorkMode

BASE_PUBLISHED_AT = datetime(2026, 8, 17, tzinfo=UTC)


class SourceStub:
    def __init__(self, name: str, jobs: list[Job]) -> None:
        self.name = name
        self._jobs = jobs

    async def search(self, query: SearchQuery) -> SourceSearchResult:
        return SourceSearchResult(source=self.name, jobs=self._jobs)


def make_job(
    sequence: int,
    title: str,
    description: str,
    country: str = "Brasil",
    work_mode: WorkMode = WorkMode.REMOTE,
) -> Job:
    return Job(
        id=f"job-{sequence}",
        source="Fonte de teste",
        source_id=str(sequence),
        title=title,
        company="Empresa de teste",
        location=f"Brasil {sequence}",
        country=country,
        work_mode=work_mode,
        description=description,
        apply_url=HttpUrl(f"https://example.com/jobs/{sequence}"),
        published_at=BASE_PUBLISHED_AT - timedelta(minutes=sequence),
    )
