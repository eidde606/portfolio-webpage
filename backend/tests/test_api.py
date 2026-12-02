import asyncio
import logging

from httpx import ASGITransport, AsyncClient

from app.features.ai_assistant.dependencies import get_assistant_service
from app.main import app


class FakeAssistantService:
    def answer(self, payload, client_address):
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


def test_assistant_route_rejects_blank_questions_before_running_the_service() -> None:
    response = asyncio.run(post_question({"question": "   ", "conversation": []}))

    assert response.status_code == 422


async def post_question(payload: dict):
    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://test",
    ) as client:
        return await client.post("/api/v1/assistant/ask", json=payload)
