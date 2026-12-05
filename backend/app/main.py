import logging
import sys
from collections.abc import Awaitable, Callable
from datetime import UTC, datetime, time, timedelta
from time import perf_counter
from typing import Annotated
from uuid import uuid4

from fastapi import Depends, FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session
from starlette.responses import Response

from app.core.config import get_settings
from app.core.database import get_session
from app.features.ai_assistant.application.contracts import (
    AssistantProviderUnavailable,
    UsageLimitExceeded,
)
from app.features.ai_assistant.router import router as assistant_router

logger = logging.getLogger(__name__)
settings = get_settings()
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s %(message)s",
    stream=sys.stdout,
)
logging.getLogger("app.features.ai_assistant.application.service").setLevel(
    logging.INFO
)

app = FastAPI(title="Portfolio Assistant API", version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)
app.include_router(assistant_router, prefix="/api/v1/assistant", tags=["assistant"])


@app.middleware("http")
async def request_diagnostics(
    request: Request, call_next: Callable[[Request], Awaitable[Response]]
) -> Response:
    request_id = uuid4().hex
    request.state.request_id = request_id
    started = perf_counter()
    try:
        response = await call_next(request)
    except Exception as error:
        logger.error(
            "HTTP request failed: request_id=%s method=%s path=%s "
            "error_type=%s total_duration_ms=%.2f",
            request_id,
            request.method,
            request.url.path,
            type(error).__name__,
            (perf_counter() - started) * 1000,
        )
        raise
    response.headers["X-Request-ID"] = request_id
    logger.info(
        "HTTP request completed: request_id=%s method=%s path=%s "
        "status_code=%d total_duration_ms=%.2f",
        request_id,
        request.method,
        request.url.path,
        response.status_code,
        (perf_counter() - started) * 1000,
    )
    return response


@app.get("/health")
def health(
    session: Annotated[Session, Depends(get_session)],
) -> dict[str, str]:
    session.execute(text("SELECT 1"))
    return {"status": "ok"}


@app.exception_handler(UsageLimitExceeded)
def handle_usage_limit(_request: Request, _error: UsageLimitExceeded) -> JSONResponse:
    now = datetime.now(UTC)
    next_reset = datetime.combine(now.date() + timedelta(days=1), time.min, tzinfo=UTC)
    retry_after = max(1, int((next_reset - now).total_seconds()))
    return JSONResponse(
        status_code=429,
        content={
            "detail": (
                "The assistant's daily usage limit has been reached. "
                "Please try again tomorrow."
            )
        },
        headers={"Retry-After": str(retry_after)},
    )


@app.exception_handler(AssistantProviderUnavailable)
def handle_provider_unavailable(
    _request: Request, _error: AssistantProviderUnavailable
) -> JSONResponse:
    return JSONResponse(
        status_code=503,
        content={"detail": "The assistant is temporarily unavailable."},
    )


@app.exception_handler(SQLAlchemyError)
def handle_database_error(_request: Request, error: SQLAlchemyError) -> JSONResponse:
    logger.error(
        "Portfolio assistant database operation failed: request_id=%s error_type=%s",
        getattr(_request.state, "request_id", "unknown"),
        type(error).__name__,
    )
    return JSONResponse(
        status_code=503,
        content={"detail": "The assistant data service is temporarily unavailable."},
    )
