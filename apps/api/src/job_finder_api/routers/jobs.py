from typing import Final, cast

import httpx
from fastapi import APIRouter, Request

from job_finder_api.config import Settings
from job_finder_api.domain.catalog import TECHNOLOGIES, Technology
from job_finder_api.domain.jobs import JobSource, SearchQuery, SearchResponse
from job_finder_api.infrastructure.repository import InMemoryJobRepository
from job_finder_api.infrastructure.sources import GreenhouseSource, GupySource, LeverSource
from job_finder_api.operations.search_jobs import search_jobs

API_PREFIX: Final = "/api/v1"


def build_jobs_router(settings: Settings) -> APIRouter:
    router = APIRouter(prefix=API_PREFIX)

    @router.get("/metadata/technologies", response_model=list[Technology], tags=["metadata"])
    async def list_technologies() -> tuple[Technology, ...]:
        return TECHNOLOGIES

    @router.post("/jobs/search", response_model=SearchResponse, tags=["jobs"])
    async def search(request: Request, query: SearchQuery) -> SearchResponse:
        client = cast(httpx.AsyncClient, request.app.state.http_client)
        sources: tuple[JobSource, ...] = (
            GupySource(client),
            GreenhouseSource(client, settings.greenhouse_boards),
            LeverSource(client, settings.lever_sites),
        )
        return await search_jobs(query, sources, InMemoryJobRepository)

    return router
