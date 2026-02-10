"""
Standardised JSON error responses — follows ERROR_REQUIREMENTS.md.

All API errors return:
  {
    "error": {
      "code": "ERROR_CODE",
      "message": "Human-readable message",
      "details": "...",   # optional; omitted in production
      "status": 4xx/5xx
    }
  }
"""

from __future__ import annotations

from typing import Any
from fastapi import Request
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException
from loguru import logger

from src.app.utilities import config

# ---------------------------------------------------------------------------
# Error codes
# ---------------------------------------------------------------------------
VALIDATION_ERROR = "VALIDATION_ERROR"
AUTH_FAILED = "AUTH_FAILED"
FORBIDDEN = "FORBIDDEN"
NOT_FOUND = "NOT_FOUND"
CONFLICT = "CONFLICT"
RATE_LIMIT_EXCEEDED = "RATE_LIMIT_EXCEEDED"
INTERNAL_ERROR = "INTERNAL_ERROR"
SERVICE_UNAVAILABLE = "SERVICE_UNAVAILABLE"


# ---------------------------------------------------------------------------
# Builder
# ---------------------------------------------------------------------------
def error_response(
    status_code: int,
    code: str,
    message: str,
    details: Any = None,
) -> JSONResponse:
    """Build a standardised JSON error response."""
    body: dict[str, Any] = {
        "error": {
            "code": code,
            "message": message,
            "status": status_code,
        }
    }
    if details is not None and config.DEBUG:
        body["error"]["details"] = details

    return JSONResponse(status_code=status_code, content=body)


# ---------------------------------------------------------------------------
# Global exception handlers (register on the FastAPI app)
# ---------------------------------------------------------------------------
async def http_exception_handler(request: Request, exc: StarletteHTTPException) -> JSONResponse:
    code_map = {
        400: VALIDATION_ERROR,
        401: AUTH_FAILED,
        403: FORBIDDEN,
        404: NOT_FOUND,
        409: CONFLICT,
        429: RATE_LIMIT_EXCEEDED,
        503: SERVICE_UNAVAILABLE,
    }
    code = code_map.get(exc.status_code, INTERNAL_ERROR)
    logger.warning(f"HTTP {exc.status_code} on {request.url.path}: {exc.detail}")
    return error_response(exc.status_code, code, str(exc.detail))


async def validation_exception_handler(
    request: Request, exc: RequestValidationError
) -> JSONResponse:
    logger.warning(f"Validation error on {request.url.path}: {exc.errors()}")
    details = exc.errors() if config.DEBUG else None
    return error_response(
        400,
        VALIDATION_ERROR,
        "Request validation failed.",
        details=details,
    )


async def unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    logger.exception(f"Unhandled error on {request.url.path}: {exc}")
    return error_response(
        500,
        INTERNAL_ERROR,
        "An unexpected error occurred.",
        details=str(exc) if config.DEBUG else None,
    )
