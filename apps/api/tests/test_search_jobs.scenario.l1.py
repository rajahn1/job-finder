import asyncio

from job_finder_api.domain.catalog import TechnologyId
from job_finder_api.domain.jobs import MAX_RESULTS, SearchQuery
from job_finder_api.infrastructure.repository import InMemoryJobRepository
from job_finder_api.operations.search_jobs import search_jobs
from job_finder_api_testing.harnesses import SourceStub, make_job


def test_search_returns_only_jobs_with_every_selected_technology() -> None:
    query = SearchQuery(
        technologies=[TechnologyId.NODE_JS, TechnologyId.NEXT_JS],
        country="Brasil",
    )
    matching = make_job(1, "Pessoa Desenvolvedora Node.js e Next.js", "TypeScript remoto")
    incomplete = make_job(2, "Pessoa Desenvolvedora Node.js", "Backend remoto")
    source = SourceStub("Fonte", [matching, incomplete])

    response = asyncio.run(search_jobs(query, (source,), InMemoryJobRepository))

    assert [job.id for job in response.jobs] == [matching.id]


def test_search_limits_results_to_product_maximum() -> None:
    query = SearchQuery(technologies=[TechnologyId.PYTHON], country="Brasil")
    jobs = [
        make_job(index, "Python Developer", "Python remoto") for index in range(MAX_RESULTS + 1)
    ]
    source = SourceStub("Fonte", jobs)

    response = asyncio.run(search_jobs(query, (source,), InMemoryJobRepository))

    assert len(response.jobs) == MAX_RESULTS


def test_search_deduplicates_the_same_role() -> None:
    query = SearchQuery(technologies=[TechnologyId.PYTHON], country="Brasil")
    original = make_job(1, "Python Developer", "Python remoto")
    duplicate = original.model_copy(update={"id": "duplicate", "source_id": "duplicate"})
    source = SourceStub("Fonte", [original, duplicate])

    response = asyncio.run(search_jobs(query, (source,), InMemoryJobRepository))

    assert [job.title for job in response.jobs] == [original.title]


def test_search_excludes_remote_jobs_outside_the_requested_country() -> None:
    query = SearchQuery(technologies=[TechnologyId.PYTHON], country="Brasil")
    brazil_job = make_job(1, "Python Developer", "Python remoto")
    foreign_job = make_job(
        2,
        "Python Developer",
        "Python remote",
        country="Portugal",
    ).model_copy(update={"location": "Portugal"})
    source = SourceStub("Fonte", [brazil_job, foreign_job])

    response = asyncio.run(search_jobs(query, (source,), InMemoryJobRepository))

    assert [job.id for job in response.jobs] == [brazil_job.id]


def test_search_does_not_treat_javascript_as_java() -> None:
    query = SearchQuery(technologies=[TechnologyId.JAVA], country="Brasil")
    java_job = make_job(1, "Java Developer", "Spring")
    javascript_job = make_job(2, "JavaScript Developer", "React")
    source = SourceStub("Fonte", [java_job, javascript_job])

    response = asyncio.run(search_jobs(query, (source,), InMemoryJobRepository))

    assert [job.id for job in response.jobs] == [java_job.id]
