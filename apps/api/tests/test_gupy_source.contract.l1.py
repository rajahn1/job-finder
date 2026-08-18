import asyncio

import httpx

from job_finder_api.domain.catalog import TechnologyId
from job_finder_api.domain.jobs import SearchQuery, WorkMode
from job_finder_api.infrastructure.sources import GupySource


def test_gupy_source_uses_specific_search_and_maps_current_contract() -> None:
    seen_request: httpx.Request | None = None

    def handler(request: httpx.Request) -> httpx.Response:
        nonlocal seen_request
        seen_request = request
        return httpx.Response(
            200,
            json={
                "data": [
                    {
                        "id": 123,
                        "name": "Pessoa Desenvolvedora Python",
                        "description": "<p>Python e FastAPI</p>",
                        "careerPageName": "Empresa Brasil",
                        "city": "São Paulo",
                        "state": "SP",
                        "country": "Brasil",
                        "jobUrl": "https://empresa.gupy.io/job/123",
                        "workplaceType": "remote",
                        "publishedDate": "2026-08-17T12:00:00Z",
                    }
                ]
            },
        )

    async def run_search() -> tuple[httpx.Request, WorkMode, str]:
        async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as client:
            result = await GupySource(client).search(
                SearchQuery(technologies=[TechnologyId.PYTHON], country="Brasil")
            )
        assert seen_request is not None
        return seen_request, result.jobs[0].work_mode, result.jobs[0].description

    request, work_mode, description = asyncio.run(run_search())

    assert request.url.params["jobName"] == "Python"
    assert request.url.params["country"] == "Brasil"
    assert request.url.params["limit"] == "40"
    assert work_mode is WorkMode.REMOTE
    assert description == "Python e FastAPI"
