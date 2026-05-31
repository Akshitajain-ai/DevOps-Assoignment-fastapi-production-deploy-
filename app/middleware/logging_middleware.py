"""
Structured JSON logging middleware.
Logs every request with: method, path, status code, duration, request ID.
"""

import time
import uuid
import logging
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response

logger = logging.getLogger("app.access")


class LoggingMiddleware(BaseHTTPMiddleware):
    """Middleware that logs all incoming requests in structured format."""

    async def dispatch(self, request: Request, call_next) -> Response:
        # Generate unique request ID
        request_id = str(uuid.uuid4())[:8]
        request.state.request_id = request_id

        # Record start time
        start_time = time.time()

        # Process the request
        try:
            response = await call_next(request)
        except Exception as exc:
            duration = round((time.time() - start_time) * 1000, 2)
            logger.error(
                "Request failed",
                extra={
                    "request_id": request_id,
                    "method": request.method,
                    "path": request.url.path,
                    "status_code": 500,
                    "duration_ms": duration,
                    "client_ip": request.client.host if request.client else "unknown",
                    "error": str(exc),
                },
            )
            raise

        # Calculate duration
        duration = round((time.time() - start_time) * 1000, 2)

        # Log the request
        logger.info(
            f"{request.method} {request.url.path} {response.status_code} {duration}ms",
            extra={
                "request_id": request_id,
                "method": request.method,
                "path": request.url.path,
                "query_params": str(request.query_params),
                "status_code": response.status_code,
                "duration_ms": duration,
                "client_ip": request.client.host if request.client else "unknown",
                "user_agent": request.headers.get("user-agent", ""),
            },
        )

        # Add request ID to response headers
        response.headers["X-Request-ID"] = request_id
        return response
