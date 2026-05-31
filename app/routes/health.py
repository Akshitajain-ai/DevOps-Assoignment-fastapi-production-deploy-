"""
Health check endpoints for monitoring and orchestration.
Provides liveness, readiness, and detailed health status.
"""

import time
import logging
from fastapi import APIRouter
from sqlalchemy import text

from app.database import async_session
from app.redis_client import ping_redis
from app.config import get_settings
from app.schemas import HealthCheck

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/health", tags=["Health"])

settings = get_settings()

# Track application start time
_start_time = time.time()


@router.get("", response_model=HealthCheck, summary="Detailed health check")
async def health_check():
    """
    Comprehensive health check that verifies:
    - Database connectivity
    - Redis connectivity
    - Application uptime
    """
    db_status = "healthy"
    redis_status = "healthy"

    # Check database
    try:
        async with async_session() as session:
            await session.execute(text("SELECT 1"))
    except Exception as e:
        db_status = f"unhealthy: {str(e)}"
        logger.error(f"Health check - DB unhealthy: {e}")

    # Check Redis
    try:
        if not await ping_redis():
            redis_status = "unhealthy: ping failed"
    except Exception as e:
        redis_status = f"unhealthy: {str(e)}"
        logger.error(f"Health check - Redis unhealthy: {e}")

    overall_status = "healthy"
    if "unhealthy" in db_status or "unhealthy" in redis_status:
        overall_status = "degraded"

    return HealthCheck(
        status=overall_status,
        version=settings.APP_VERSION,
        uptime_seconds=round(time.time() - _start_time, 2),
        database=db_status,
        redis=redis_status,
    )


@router.get("/live", summary="Liveness probe")
async def liveness():
    """
    Liveness probe for container orchestration.
    Returns 200 if the application process is running.
    """
    return {"status": "alive"}


@router.get("/ready", summary="Readiness probe")
async def readiness():
    """
    Readiness probe for container orchestration.
    Returns 200 only if the application can serve traffic
    (database and Redis are reachable).
    """
    # Check database
    try:
        async with async_session() as session:
            await session.execute(text("SELECT 1"))
    except Exception:
        return {"status": "not ready", "reason": "database unavailable"}

    # Check Redis
    try:
        if not await ping_redis():
            return {"status": "not ready", "reason": "redis unavailable"}
    except Exception:
        return {"status": "not ready", "reason": "redis unavailable"}

    return {"status": "ready"}
