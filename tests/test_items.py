"""
Tests for Item CRUD endpoints.
"""

import pytest


@pytest.mark.anyio
async def test_create_item(client):
    """Test creating a new item."""
    payload = {"title": "Test Item", "description": "A test description"}
    response = await client.post("/api/v1/items", json=payload)
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "Test Item"
    assert data["description"] == "A test description"
    assert "id" in data
    assert "created_at" in data


@pytest.mark.anyio
async def test_list_items(client):
    """Test listing items with pagination."""
    response = await client.get("/api/v1/items?page=1&per_page=10")
    assert response.status_code == 200
    data = response.json()
    assert "items" in data
    assert "total" in data
    assert "page" in data
    assert "per_page" in data


@pytest.mark.anyio
async def test_get_item_not_found(client):
    """Test getting a non-existent item returns 404."""
    response = await client.get("/api/v1/items/99999")
    assert response.status_code == 404


@pytest.mark.anyio
async def test_delete_item_not_found(client):
    """Test deleting a non-existent item returns 404."""
    response = await client.delete("/api/v1/items/99999")
    assert response.status_code == 404
