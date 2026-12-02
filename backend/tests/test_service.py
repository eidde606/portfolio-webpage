import logging
from datetime import date
from pathlib import Path

import pytest
from pydantic import SecretStr

from app.core.config import Settings
from app.features.ai_assistant.application.contracts import (
    AssistantProviderUnavailable,
    EmbeddedText,
    GeneratedAnswer,
    RetrievedChunk,
    UsageLimitExceeded,
)
from app.features.ai_assistant.application.service import NO_ANSWER, AssistantService
from app.features.ai_assistant.chunking import (
    load_markdown_document,
    split_into_chunks,
)
from app.features.ai_assistant.schemas import AssistantQuestion


class FakeRepository:
    def __init__(
        self,
        chunks: list[RetrievedChunk] | None = None,
        allow_request: bool = True,
    ) -> None:
        self.chunks = chunks or []
        self.allow_request = allow_request
        self.reservations = []
        self.usage = []

    def reserve_request(
        self,
        usage_date: date,
        client_hash: str,
        client_limit: int,
        total_limit: int,
    ) -> bool:
        self.reservations.append((usage_date, client_hash))
        return self.allow_request

    def retrieve(self, embedding: list[float], limit: int) -> list[RetrievedChunk]:
        return self.chunks[:limit]

    def record_usage(
        self,
        usage_date: date,
        client_hash: str,
        prompt_tokens: int,
        completion_tokens: int,
    ) -> None:
        self.usage.append((prompt_tokens, completion_tokens))


class FakeProvider:
    def __init__(
        self,
        source_ids: list[str] | None = None,
        is_configured: bool = True,
        answer: str = "The project is in development.",
    ) -> None:
        self.source_ids = source_ids or []
        self.is_configured = is_configured
        self.answer = answer
        self.embedding_calls = 0
        self.generation_calls = 0

    def embed(self, text: str) -> EmbeddedText:
        self.embedding_calls += 1
        return EmbeddedText(vector=[0.1, 0.2], prompt_tokens=4)

    def generate(
        self,
        question: str,
        conversation: list,
        context: list[RetrievedChunk],
        max_output_tokens: int,
    ) -> GeneratedAnswer:
        self.generation_calls += 1
        return GeneratedAnswer(
            answer=self.answer,
            source_ids=self.source_ids,
            prompt_tokens=30,
            completion_tokens=8,
        )


def make_chunk(
    identifier: str = "chunk-1",
    similarity: float = 0.9,
    content: str = "The project is in development.",
) -> RetrievedChunk:
    return RetrievedChunk(
        id=identifier,
        source="projects/example.md",
        title="Example project",
        path="/projects/example",
        content=content,
        similarity=similarity,
    )


def make_settings() -> Settings:
    return Settings(
        _env_file=None,
        rate_limit_hash_secret=SecretStr("test-secret-value"),
    )


def test_answer_uses_relevant_sources_and_records_token_usage() -> None:
    repository = FakeRepository([make_chunk()])
    provider = FakeProvider(source_ids=["chunk-1"])
    service = AssistantService(repository, provider, make_settings())

    answer = service.answer(
        AssistantQuestion(question="What is the status?"), "127.0.0.1"
    )

    assert answer.answer == "The project is in development."
    assert answer.sources[0].path == "/projects/example"
    assert repository.usage == [(4, 0), (30, 8)]
    assert provider.generation_calls == 1
    assert repository.reservations[0][1] != "127.0.0.1"


def test_no_relevant_sources_logs_scores_without_question_or_content(
    caplog: pytest.LogCaptureFixture,
) -> None:
    question_text = "What is the secret project?"
    source_content = "PRIVATE source paragraph"
    repository = FakeRepository([make_chunk(similarity=0.1, content=source_content)])
    provider = FakeProvider()
    service = AssistantService(repository, provider, make_settings())

    with caplog.at_level(logging.INFO):
        answer = service.answer(AssistantQuestion(question=question_text), "127.0.0.1")

    assert answer.answer == NO_ANSWER
    assert answer.sources == []
    assert provider.generation_calls == 0
    assert "retrieved_chunks=1" in caplog.text
    assert "relevant_chunks=0" in caplog.text
    assert "similarity_scores=[0.1]" in caplog.text
    assert "reason=below_similarity_threshold" in caplog.text
    assert question_text not in caplog.text
    assert source_content not in caplog.text


def test_uncited_generation_logs_fallback_reason(
    caplog: pytest.LogCaptureFixture,
) -> None:
    repository = FakeRepository([make_chunk()])
    provider = FakeProvider(source_ids=["not-a-retrieved-source"])
    service = AssistantService(repository, provider, make_settings())

    with caplog.at_level(logging.INFO):
        answer = service.answer(
            AssistantQuestion(question="What is the status?"), "127.0.0.1"
        )

    assert answer.answer == NO_ANSWER
    assert answer.sources == []
    assert "reason=no_retrieved_source_cited" in caplog.text


def test_valid_source_with_unsupported_claim_logs_fallback_reason(
    caplog: pytest.LogCaptureFixture,
) -> None:
    repository = FakeRepository([make_chunk()])
    provider = FakeProvider(
        source_ids=["chunk-1"],
        answer="The project serves thousands of customers.",
    )
    service = AssistantService(repository, provider, make_settings())

    with caplog.at_level(logging.INFO):
        answer = service.answer(
            AssistantQuestion(question="What is the status?"), "127.0.0.1"
        )

    assert answer.answer == NO_ANSWER
    assert answer.sources == []
    assert "reason=answer_not_verbatim_in_cited_source" in caplog.text
    assert provider.answer not in caplog.text


def test_verbatim_answer_allows_markdown_line_wraps() -> None:
    source = "projects/ai-marketing-studio.md"
    knowledge_path = Path(__file__).resolve().parents[1] / "knowledge" / source
    document = load_markdown_document(
        source=source,
        content=knowledge_path.read_text(encoding="utf-8"),
        path="/projects/ai-marketing-studio",
    )
    [chunk] = split_into_chunks(document)
    answer_text = (
        "AI Marketing Studio is an AI-enabled marketing platform intended to "
        "help small businesses plan and draft marketing content."
    )
    retrieved_chunk = RetrievedChunk(
        id=chunk.id,
        source=chunk.source,
        title=chunk.title,
        path=chunk.path,
        content=chunk.content,
        similarity=0.9,
    )
    repository = FakeRepository([retrieved_chunk])
    provider = FakeProvider(source_ids=[chunk.id], answer=answer_text)
    service = AssistantService(repository, provider, make_settings())

    answer = service.answer(
        AssistantQuestion(question="What is AI Marketing Studio?"), "127.0.0.1"
    )

    assert answer.answer == answer_text
    assert answer.sources[0].path == "/projects/ai-marketing-studio"


@pytest.mark.parametrize(
    ("question", "expected_answer"),
    [
        (
            "Hello!",
            "Hi! Ask me about Eddie's portfolio, projects, or technical expertise.",
        ),
        (
            "¡Hola!",
            (
                "¡Hola! Puedes preguntarme sobre el portafolio, los proyectos o "
                "los conocimientos técnicos."
            ),
        ),
    ],
)
def test_simple_greetings_skip_rag(question: str, expected_answer: str) -> None:
    repository = FakeRepository()
    provider = FakeProvider()
    service = AssistantService(repository, provider, make_settings())

    answer = service.answer(AssistantQuestion(question=question), "127.0.0.1")

    assert answer.answer == expected_answer
    assert answer.sources == []
    assert provider.embedding_calls == 0
    assert provider.generation_calls == 0


def test_empty_generation_returns_not_verified_answer() -> None:
    repository = FakeRepository([make_chunk()])
    provider = FakeProvider(source_ids=[], answer="")
    service = AssistantService(repository, provider, make_settings())

    answer = service.answer(
        AssistantQuestion(question="What is the status?"), "127.0.0.1"
    )

    assert answer.answer == NO_ANSWER
    assert answer.sources == []


def test_usage_limit_prevents_embedding_and_generation() -> None:
    repository = FakeRepository(allow_request=False)
    provider = FakeProvider()
    service = AssistantService(repository, provider, make_settings())

    with pytest.raises(UsageLimitExceeded):
        service.answer(AssistantQuestion(question="What is the status?"), "127.0.0.1")

    assert provider.embedding_calls == 0
    assert provider.generation_calls == 0


def test_missing_provider_configuration_does_not_consume_request_budget() -> None:
    repository = FakeRepository()
    provider = FakeProvider(is_configured=False)
    service = AssistantService(repository, provider, make_settings())

    with pytest.raises(AssistantProviderUnavailable, match="not configured"):
        service.answer(AssistantQuestion(question="What is the status?"), "127.0.0.1")

    assert repository.reservations == []
    assert provider.embedding_calls == 0
