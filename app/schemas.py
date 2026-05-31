"""
Pydantic v2 schemas for request/response validation.
"""

from datetime import datetime
from pydantic import BaseModel, ConfigDict


# ---------- Item Schemas ----------

class ItemCreate(BaseModel):
    """Schema for creating a new item."""
    title: str
    description: str | None = None


class ItemUpdate(BaseModel):
    """Schema for updating an existing item."""
    title: str | None = None
    description: str | None = None


class ItemResponse(BaseModel):
    """Schema for item response."""
    id: int
    title: str
    description: str | None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ItemListResponse(BaseModel):
    """Schema for paginated item list response."""
    items: list[ItemResponse]
    total: int
    page: int
    per_page: int


# ---------- Health Check Schemas ----------

class HealthCheck(BaseModel):
    """Schema for health check response."""
    status: str
    version: str
    uptime_seconds: float
    database: str
    redis: str


class MessageResponse(BaseModel):
    """Generic message response."""
    message: str
    detail: str | None = None
