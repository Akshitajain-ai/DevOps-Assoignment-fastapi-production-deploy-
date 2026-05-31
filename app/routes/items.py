"""
CRUD routes for the Item resource.
Includes Redis caching for GET requests.
"""

import json
import logging
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.redis_client import get_redis
from app.models import Item
from app.schemas import (
    ItemCreate,
    ItemUpdate,
    ItemResponse,
    ItemListResponse,
    MessageResponse,
)

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/v1/items", tags=["Items"])

CACHE_TTL = 300  # 5 minutes


@router.get("", response_model=ItemListResponse, summary="List all items")
async def list_items(
    page: int = Query(1, ge=1, description="Page number"),
    per_page: int = Query(10, ge=1, le=100, description="Items per page"),
    db: AsyncSession = Depends(get_db),
    redis=Depends(get_redis),
):
    """Retrieve a paginated list of items with Redis caching."""
    cache_key = f"items:list:page={page}:per_page={per_page}"

    # Try cache first
    try:
        cached = await redis.get(cache_key)
        if cached:
            logger.debug(f"Cache hit for {cache_key}")
            return ItemListResponse(**json.loads(cached))
    except Exception as e:
        logger.warning(f"Redis cache read failed: {e}")

    # Query database
    offset = (page - 1) * per_page
    total_query = await db.execute(select(func.count(Item.id)))
    total = total_query.scalar()

    result = await db.execute(
        select(Item)
        .order_by(Item.created_at.desc())
        .offset(offset)
        .limit(per_page)
    )
    items = result.scalars().all()

    response = ItemListResponse(
        items=[ItemResponse.model_validate(item) for item in items],
        total=total,
        page=page,
        per_page=per_page,
    )

    # Cache the result
    try:
        await redis.setex(cache_key, CACHE_TTL, response.model_dump_json())
    except Exception as e:
        logger.warning(f"Redis cache write failed: {e}")

    return response


@router.get("/{item_id}", response_model=ItemResponse, summary="Get item by ID")
async def get_item(
    item_id: int,
    db: AsyncSession = Depends(get_db),
    redis=Depends(get_redis),
):
    """Retrieve a single item by its ID with Redis caching."""
    cache_key = f"items:detail:{item_id}"

    # Try cache first
    try:
        cached = await redis.get(cache_key)
        if cached:
            logger.debug(f"Cache hit for {cache_key}")
            return ItemResponse(**json.loads(cached))
    except Exception as e:
        logger.warning(f"Redis cache read failed: {e}")

    result = await db.execute(select(Item).where(Item.id == item_id))
    item = result.scalar_one_or_none()

    if not item:
        raise HTTPException(status_code=404, detail="Item not found")

    response = ItemResponse.model_validate(item)

    # Cache the result
    try:
        await redis.setex(cache_key, CACHE_TTL, response.model_dump_json())
    except Exception as e:
        logger.warning(f"Redis cache write failed: {e}")

    return response


@router.post("", response_model=ItemResponse, status_code=201, summary="Create item")
async def create_item(
    item_data: ItemCreate,
    db: AsyncSession = Depends(get_db),
    redis=Depends(get_redis),
):
    """Create a new item."""
    item = Item(**item_data.model_dump())
    db.add(item)
    await db.flush()
    await db.refresh(item)

    logger.info(f"Created item: id={item.id}, title='{item.title}'")

    # Invalidate list cache
    await _invalidate_list_cache(redis)

    return ItemResponse.model_validate(item)


@router.put("/{item_id}", response_model=ItemResponse, summary="Update item")
async def update_item(
    item_id: int,
    item_data: ItemUpdate,
    db: AsyncSession = Depends(get_db),
    redis=Depends(get_redis),
):
    """Update an existing item."""
    result = await db.execute(select(Item).where(Item.id == item_id))
    item = result.scalar_one_or_none()

    if not item:
        raise HTTPException(status_code=404, detail="Item not found")

    update_data = item_data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(item, key, value)

    await db.flush()
    await db.refresh(item)

    logger.info(f"Updated item: id={item.id}")

    # Invalidate caches
    await _invalidate_item_cache(redis, item_id)

    return ItemResponse.model_validate(item)


@router.delete("/{item_id}", response_model=MessageResponse, summary="Delete item")
async def delete_item(
    item_id: int,
    db: AsyncSession = Depends(get_db),
    redis=Depends(get_redis),
):
    """Delete an item by its ID."""
    result = await db.execute(select(Item).where(Item.id == item_id))
    item = result.scalar_one_or_none()

    if not item:
        raise HTTPException(status_code=404, detail="Item not found")

    await db.delete(item)

    logger.info(f"Deleted item: id={item_id}")

    # Invalidate caches
    await _invalidate_item_cache(redis, item_id)

    return MessageResponse(message="Item deleted successfully")


async def _invalidate_list_cache(redis):
    """Invalidate all list caches."""
    try:
        keys = []
        async for key in redis.scan_iter(match="items:list:*"):
            keys.append(key)
        if keys:
            await redis.delete(*keys)
    except Exception as e:
        logger.warning(f"Cache invalidation failed: {e}")


async def _invalidate_item_cache(redis, item_id: int):
    """Invalidate caches for a specific item and all list caches."""
    try:
        await redis.delete(f"items:detail:{item_id}")
        await _invalidate_list_cache(redis)
    except Exception as e:
        logger.warning(f"Cache invalidation failed: {e}")
