"""
Tests for health check endpoints.
"""

import pytest


@pytest.mark.anyio
async def test_root_endpoint(client):
    """Test the root endpoint returns API info."""
    response = await client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert "app" in data
    assert "version" in data
    assert "health" in data


@pytest.mark.anyio
async def test_liveness_probe(client):
    """Test the liveness probe returns alive status."""
    response = await client.get("/health/live")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "alive"


@pytest.mark.anyio
async def test_health_check(client):
    """Test the detailed health check endpoint."""
    response = await client.get("/health")
    # May be 200 even if DB/Redis are unavailable (returns degraded status)
    assert response.status_code == 200
    data = response.json()
    assert "status" in data
    assert "version" in data
    assert "uptime_seconds" in data
    assert "database" in data
    assert "redis" in data
