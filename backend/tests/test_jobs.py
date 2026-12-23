from __future__ import annotations

import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_list_jobs_and_detail(client: AsyncClient):
    # Public list jobs
    res = await client.get("/jobs")
    assert res.status_code == 200
    assert isinstance(res.json(), list)

    # Health check
    health_res = await client.get("/health")
    assert health_res.status_code == 200
    assert health_res.json() == {"status": "ok"}
