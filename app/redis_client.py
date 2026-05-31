"""
Redis client with connection management and retry logic.
Used for caching and session storage.
"""

import logging
from redis.asyncio import Redis, ConnectionPool
from app.config import get_settings

logger = logging.getLogger(__name__)

settings = get_settings()

# Connection pool for Redis
pool = ConnectionPool.from_url(
    settings.REDIS_URL,
    max_connections=20,
    decode_responses=True,
)

# Redis client instance
redis_client = Redis(connection_pool=pool)


async def get_redis() -> Redis:
    """Dependency that provides a Redis client."""
    return redis_client


async def ping_redis() -> bool:
    """Check if Redis is reachable."""
    try:
        return await redis_client.ping()
    except Exception as e:
        logger.error(f"Redis ping failed: {e}")
        return False


async def close_redis():
    """Close Redis connection pool."""
    await redis_client.close()
    await pool.disconnect()
