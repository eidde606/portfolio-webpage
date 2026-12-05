import asyncio
import logging

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy.exc import SQLAlchemyError

from app.core.database import get_session
from app.features.ai_assistant.dependencies import get_assistant_service
from app.main import app


class FakeAssistantService:
    def answer(self, payload, client_address, request_id=None):
        return {
            "answer": "The project is in development.",
            "sources": [{"title": "Project overview", "path": "/projects/example"}],
        }


def test_retrieval_diagnostics_are_enabled_at_info_level() -> None:
    logger = logging.getLogger("app.features.ai_assistant.application.service")

    assert logger.isEnabledFor(logging.INFO)


def test_assistant_route_returns_a_validated_answer_and_source() -> None:
    app.dependency_overrides[get_assistant_service] = FakeAssistantService

    try:
        response = asyncio.run(
            post_question(
                {"question": "What is the project status?", "conversation": []}
            )
        )
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 200
    assert response.json()["answer"] == "The project is in development."
    assert response.json()["sources"][0]["path"] == "/projects/example"
    assert len(response.headers["x-request-id"]) == 32


def test_assistant_route_rejects_blank_questions_before_running_the_service() -> None:
    response = asyncio.run(post_question({"question": "   ", "conversation": []}))

    assert response.status_code == 422


def test_root_path_is_not_the_health_endpoint() -> None:
    response = asyncio.run(get_root())

    assert response.status_code == 404
    assert len(response.headers["x-request-id"]) == 32


def test_database_failure_returns_safe_correlated_health_error(
    caplog: pytest.LogCaptureFixture,
) -> None:
    class FailingSession:
        def execute(self, _statement):
            raise SQLAlchemyError("PRIVATE_DATABASE_DETAIL")

    app.dependency_overrides[get_session] = FailingSession

    try:
        with caplog.at_level(logging.ERROR):
            response = asyncio.run(get_health())
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 503
    assert response.json() == {
        "detail": "The assistant data service is temporarily unavailable."
    }
    assert len(response.headers["x-request-id"]) == 32
    assert "PRIVATE_DATABASE_DETAIL" not in caplog.text


async def post_question(payload: dict):
    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://test",
    ) as client:
        return await client.post("/api/v1/assistant/ask", json=payload)


async def get_root():
    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://test",
    ) as client:
        return await client.get("/")


async def get_health():
    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://test",
    ) as client:
        return await client.get("/health")
