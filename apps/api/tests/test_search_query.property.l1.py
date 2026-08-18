import pytest
from pydantic import ValidationError

from job_finder_api.domain.catalog import TechnologyId
from job_finder_api.domain.jobs import MAX_TECHNOLOGIES, SearchQuery


def test_search_query_requires_at_least_one_technology() -> None:
    with pytest.raises(ValidationError):
        SearchQuery(technologies=[], country="Brasil")


def test_search_query_rejects_more_than_the_supported_technology_count() -> None:
    technologies = list(TechnologyId)[: MAX_TECHNOLOGIES + 1]

    with pytest.raises(ValidationError):
        SearchQuery(technologies=technologies, country="Brasil")


def test_search_query_rejects_duplicate_technologies() -> None:
    with pytest.raises(ValidationError):
        SearchQuery(
            technologies=[TechnologyId.NODE_JS, TechnologyId.NODE_JS],
            country="Brasil",
        )
