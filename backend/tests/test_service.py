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
    GroundingEvidence,
    RetrievedChunk,
    UsageLimitExceeded,
)
from app.features.ai_assistant.application.service import NO_ANSWER, AssistantService
from app.features.ai_assistant.chunking import (
    load_markdown_document,
    split_into_chunks,
)
from app.features.ai_assistant.schemas import AssistantQuestion, ConversationMessage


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

    def retrieve(
        self, embedding: list[float], limit: int, embedding_model: str
    ) -> list[RetrievedChunk]:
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
        evidence: list[GroundingEvidence] | None = None,
    ) -> None:
        self.source_ids = source_ids or []
        self.is_configured = is_configured
        self.answer = answer
        self.evidence = evidence
        self.embedding_calls = 0
        self.generation_calls = 0
        self.embedded_texts = []
        self.generated_conversations = []

    def embed(self, text: str) -> EmbeddedText:
        self.embedding_calls += 1
        self.embedded_texts.append(text)
        return EmbeddedText(vector=[0.1, 0.2], prompt_tokens=4)

    def generate(
        self,
        question: str,
        conversation: list,
        context: list[RetrievedChunk],
        max_output_tokens: int,
    ) -> GeneratedAnswer:
        self.generation_calls += 1
        self.generated_conversations.append(conversation)
        evidence = self.evidence
        if evidence is None:
            chunks_by_id = {chunk.id: chunk for chunk in context}
            evidence = [
                GroundingEvidence(
                    source_id=source_id,
                    quote=chunks_by_id[source_id].content[:1000],
                )
                for source_id in self.source_ids
                if source_id in chunks_by_id
            ]
        return GeneratedAnswer(
            answer=self.answer,
            source_ids=self.source_ids,
            evidence=evidence,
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


def marketing_studio_chunk() -> RetrievedChunk:
    source = "projects/ai-marketing-studio.md"
    knowledge_path = Path(__file__).resolve().parents[1] / "knowledge" / source
    document = load_markdown_document(
        source=source,
        content=knowledge_path.read_text(encoding="utf-8"),
        path="/projects/ai-marketing-studio",
    )
    [chunk] = split_into_chunks(document)
    return RetrievedChunk(
        id=chunk.id,
        source=chunk.source,
        title=chunk.title,
        path=chunk.path,
        content=chunk.content,
        similarity=0.9,
    )


def make_project_chunk(
    identifier: str, title: str, content: str, similarity: float = 0.9
) -> RetrievedChunk:
    slug = title.casefold().replace(" ", "-")
    return RetrievedChunk(
        id=identifier,
        source=f"projects/{slug}.md",
        title=title,
        path=f"/projects/{slug}",
        content=content,
        similarity=similarity,
    )


MARKETING_STUDIO_STACK_QUOTE = (
    "Its stated technology choices are React, TypeScript, FastAPI, PostgreSQL, "
    "SQLAlchemy, Alembic, and LLM APIs."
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
        answer="The project serves 100 customers.",
    )
    service = AssistantService(repository, provider, make_settings())

    with caplog.at_level(logging.INFO):
        answer = service.answer(
            AssistantQuestion(question="What is the status?"), "127.0.0.1"
        )

    assert answer.answer == NO_ANSWER
    assert answer.sources == []
    assert "reason=low_term_coverage,unsupported_numeric_or_acronym_claim" in (
        caplog.text
    )
    assert "term_coverage=" in caplog.text
    assert "unsupported_anchor_count=1" in caplog.text
    assert provider.answer not in caplog.text


def test_ai_marketing_studio_technology_question_uses_verified_project_stack(
    caplog: pytest.LogCaptureFixture,
) -> None:
    source = "projects/ai-marketing-studio.md"
    knowledge_path = Path(__file__).resolve().parents[1] / "knowledge" / source
    document = load_markdown_document(
        source=source,
        content=knowledge_path.read_text(encoding="utf-8"),
        path="/projects/ai-marketing-studio",
    )
    [chunk] = split_into_chunks(document)
    stack_quote = (
        "Its stated technology choices are React, TypeScript, FastAPI, PostgreSQL, "
        "SQLAlchemy, Alembic, and LLM APIs."
    )
    retrieved_chunk = RetrievedChunk(
        id=chunk.id,
        source=chunk.source,
        title=chunk.title,
        path=chunk.path,
        content=chunk.content,
        similarity=0.9,
    )
    provider = FakeProvider(
        source_ids=[chunk.id],
        answer=(
            "AI Marketing Studio: React, TypeScript, FastAPI, PostgreSQL, SQLAlchemy, "
            "Alembic, and LLM APIs."
        ),
        evidence=[GroundingEvidence(source_id=chunk.id, quote=stack_quote)],
    )
    service = AssistantService(
        FakeRepository([retrieved_chunk]), provider, make_settings()
    )
    request_id = "test-request-id"
    question_text = "What technologies did Eddie use to build AI Marketing Studio?"

    with caplog.at_level(logging.INFO):
        answer = service.answer(
            AssistantQuestion(question=question_text),
            "127.0.0.1",
            request_id=request_id,
        )

    assert answer.answer == provider.answer
    assert [source.path for source in answer.sources] == [
        "/projects/ai-marketing-studio"
    ]
    assert "reason=unsupported_numeric_or_acronym_claim" not in caplog.text
    assert f"request_id={request_id}" in caplog.text
    assert "retrieval_duration_ms=" in caplog.text
    assert "generation_duration_ms=" in caplog.text
    assert "validation_duration_ms=" in caplog.text
    assert "embedding_prompt_tokens=4" in caplog.text
    assert question_text not in caplog.text
    assert "Assistant recovery:" not in caplog.text


def test_ai_marketing_studio_technology_question_rejects_unsupported_claim(
    caplog: pytest.LogCaptureFixture,
) -> None:
    source = "projects/ai-marketing-studio.md"
    knowledge_path = Path(__file__).resolve().parents[1] / "knowledge" / source
    document = load_markdown_document(
        source=source,
        content=knowledge_path.read_text(encoding="utf-8"),
        path="/projects/ai-marketing-studio",
    )
    [chunk] = split_into_chunks(document)
    stack_quote = (
        "Its stated technology choices are React, TypeScript, FastAPI, PostgreSQL, "
        "SQLAlchemy, Alembic, and LLM APIs."
    )
    retrieved_chunk = RetrievedChunk(
        id=chunk.id,
        source=chunk.source,
        title=chunk.title,
        path=chunk.path,
        content=chunk.content,
        similarity=0.9,
    )
    provider = FakeProvider(
        source_ids=[chunk.id],
        answer=(
            "React, TypeScript, FastAPI, PostgreSQL 16, SQLAlchemy, Alembic, and "
            "LLM APIs."
        ),
        evidence=[GroundingEvidence(source_id=chunk.id, quote=stack_quote)],
    )
    service = AssistantService(
        FakeRepository([retrieved_chunk]), provider, make_settings()
    )

    with caplog.at_level(logging.INFO):
        answer = service.answer(
            AssistantQuestion(
                question="What technologies did Eddie use to build AI Marketing Studio?"
            ),
            "127.0.0.1",
        )

    assert answer.answer == NO_ANSWER
    assert answer.sources == []
    assert "reason=unsupported_numeric_or_acronym_claim" in caplog.text
    assert "citation_evidence_valid=true" in caplog.text
    assert "generation_completion_tokens=8" in caplog.text


def test_captured_unqualified_stack_answer_recovers_from_validated_source(
    caplog: pytest.LogCaptureFixture,
) -> None:
    chunk = marketing_studio_chunk()
    answer_text = (
        "Eddie used React, TypeScript, FastAPI, PostgreSQL, SQLAlchemy, Alembic, "
        "and LLM APIs to build AI Marketing Studio."
    )
    provider = FakeProvider(
        source_ids=[chunk.id],
        answer=answer_text,
        evidence=[
            GroundingEvidence(source_id=chunk.id, quote=MARKETING_STUDIO_STACK_QUOTE)
        ],
    )
    service = AssistantService(FakeRepository([chunk]), provider, make_settings())

    with caplog.at_level(logging.INFO):
        answer = service.answer(
            AssistantQuestion(
                question="What technologies did Eddie use to build AI Marketing Studio?"
            ),
            "127.0.0.1",
        )

    assert answer.answer == MARKETING_STUDIO_STACK_QUOTE
    assert [source.path for source in answer.sources] == [
        "/projects/ai-marketing-studio"
    ]
    assert "kind=deterministic_stack outcome=attempt" in caplog.text
    assert "outcome=success reason=validated_source_statement" in caplog.text
    assert "unsupported_stack_framing" in caplog.text
    assert provider.generation_calls == 1
    assert answer_text not in caplog.text


def test_recovery_preserves_a_different_projects_planned_stack() -> None:
    chunk = make_project_chunk(
        "atlas",
        "Atlas",
        "Atlas is a project in development. Its planned technology stack includes "
        "Rails, Sidekiq, and Redis.",
    )
    quote = (
        "Atlas is a project in development. Its planned technology stack includes "
        "Rails, Sidekiq, and Redis."
    )
    provider = FakeProvider(
        source_ids=[chunk.id],
        answer="Eddie used Rails, Sidekiq, and Redis to build Atlas.",
        evidence=[GroundingEvidence(source_id=chunk.id, quote=quote)],
    )
    service = AssistantService(FakeRepository([chunk]), provider, make_settings())

    answer = service.answer(
        AssistantQuestion(question="What technologies did Eddie use to build Atlas?"),
        "127.0.0.1",
    )

    assert answer.answer == (
        "Its planned technology stack includes Rails, Sidekiq, and Redis."
    )
    assert "used" not in answer.answer.casefold()
    assert answer.sources[0].path == "/projects/atlas"


def test_ambiguous_project_references_reject_stack_recovery(
    caplog: pytest.LogCaptureFixture,
) -> None:
    alpha = make_project_chunk(
        "alpha",
        "Alpha",
        "Alpha's stated technology choices are React and FastAPI.",
    )
    beta = make_project_chunk(
        "beta",
        "Beta",
        "Beta's planned technology stack includes Django and Celery.",
    )
    provider = FakeProvider(
        source_ids=[alpha.id, beta.id],
        answer="Eddie used React and Django.",
        evidence=[
            GroundingEvidence(
                source_id=alpha.id,
                quote="Alpha's stated technology choices are React and FastAPI.",
            ),
            GroundingEvidence(
                source_id=beta.id,
                quote="Beta's planned technology stack includes Django and Celery.",
            ),
        ],
    )
    service = AssistantService(FakeRepository([alpha, beta]), provider, make_settings())

    with caplog.at_level(logging.INFO):
        answer = service.answer(
            AssistantQuestion(
                question="What technologies did Eddie use to build Alpha and Beta?"
            ),
            "127.0.0.1",
        )

    assert answer.answer == NO_ANSWER
    assert answer.sources == []
    assert "outcome=rejected reason=project_reference_ambiguous" in caplog.text
    assert "project_candidate_count=2" in caplog.text
    assert "kind=deterministic_stack outcome=attempt" not in caplog.text


@pytest.mark.parametrize(
    ("citation_mode", "expected_reason"),
    [
        ("missing", "missing_citations"),
        ("invalid_quote", "no_retrieved_source_cited"),
    ],
)
def test_recovery_requires_valid_original_citations(
    citation_mode: str,
    expected_reason: str,
    caplog: pytest.LogCaptureFixture,
) -> None:
    chunk = marketing_studio_chunk()
    if citation_mode == "missing":
        source_ids = []
        evidence = []
    else:
        source_ids = [chunk.id]
        evidence = [
            GroundingEvidence(
                source_id=chunk.id,
                quote="A fabricated stack quote.",
            )
        ]
    provider = FakeProvider(
        source_ids=source_ids,
        answer=(
            "Eddie used React, TypeScript, FastAPI, PostgreSQL, SQLAlchemy, "
            "Alembic, and LLM APIs to build AI Marketing Studio."
        ),
        evidence=evidence,
    )
    service = AssistantService(FakeRepository([chunk]), provider, make_settings())

    with caplog.at_level(logging.INFO):
        answer = service.answer(
            AssistantQuestion(
                question="What technologies did Eddie use to build AI Marketing Studio?"
            ),
            "127.0.0.1",
        )

    assert answer.answer == NO_ANSWER
    assert answer.sources == []
    assert f"reason={expected_reason}" in caplog.text
    assert "kind=deterministic_stack outcome=attempt" not in caplog.text


def test_invented_stack_item_prevents_recovery(
    caplog: pytest.LogCaptureFixture,
) -> None:
    chunk = marketing_studio_chunk()
    answer_text = (
        "Eddie used React, TypeScript, FastAPI, PostgreSQL, SQLAlchemy, Alembic, "
        "LLM APIs, and Django to build AI Marketing Studio."
    )
    provider = FakeProvider(
        source_ids=[chunk.id],
        answer=answer_text,
        evidence=[
            GroundingEvidence(source_id=chunk.id, quote=MARKETING_STUDIO_STACK_QUOTE)
        ],
    )
    service = AssistantService(FakeRepository([chunk]), provider, make_settings())

    with caplog.at_level(logging.INFO):
        answer = service.answer(
            AssistantQuestion(
                question="What technologies did Eddie use to build AI Marketing Studio?"
            ),
            "127.0.0.1",
        )

    assert answer.answer == NO_ANSWER
    assert "unsupported_stack_item" in caplog.text
    assert "kind=deterministic_stack outcome=attempt" not in caplog.text


def test_unsupported_completion_claim_prevents_recovery(
    caplog: pytest.LogCaptureFixture,
) -> None:
    chunk = marketing_studio_chunk()
    answer_text = (
        "Eddie used React, TypeScript, FastAPI, PostgreSQL, SQLAlchemy, Alembic, "
        "and LLM APIs to build AI Marketing Studio. The project is complete."
    )
    provider = FakeProvider(
        source_ids=[chunk.id],
        answer=answer_text,
        evidence=[
            GroundingEvidence(source_id=chunk.id, quote=MARKETING_STUDIO_STACK_QUOTE)
        ],
    )
    service = AssistantService(FakeRepository([chunk]), provider, make_settings())

    with caplog.at_level(logging.INFO):
        answer = service.answer(
            AssistantQuestion(
                question="What technologies did Eddie use to build AI Marketing Studio?"
            ),
            "127.0.0.1",
        )

    assert answer.answer == NO_ANSWER
    assert "project_status_conflict" in caplog.text
    assert "kind=deterministic_stack outcome=attempt" not in caplog.text


def test_unrelated_question_does_not_trigger_stack_recovery(
    caplog: pytest.LogCaptureFixture,
) -> None:
    chunk = marketing_studio_chunk()
    provider = FakeProvider(
        source_ids=[chunk.id],
        answer="The project serves 100 customers.",
        evidence=[
            GroundingEvidence(
                source_id=chunk.id, quote="The project is in development."
            )
        ],
    )
    service = AssistantService(FakeRepository([chunk]), provider, make_settings())

    with caplog.at_level(logging.INFO):
        answer = service.answer(
            AssistantQuestion(question="How much revenue did the project generate?"),
            "127.0.0.1",
        )

    assert answer.answer == NO_ANSWER
    assert "unsupported_numeric_or_acronym_claim" in caplog.text
    assert "kind=deterministic_stack" not in caplog.text


def test_recovery_without_an_explicit_stack_statement_keeps_fallback(
    caplog: pytest.LogCaptureFixture,
) -> None:
    quote = "React and FastAPI are important technologies for Beacon."
    chunk = make_project_chunk("beacon", "Beacon", quote)
    provider = FakeProvider(
        source_ids=[chunk.id],
        answer="Eddie used React and FastAPI to build Beacon.",
        evidence=[GroundingEvidence(source_id=chunk.id, quote=quote)],
    )
    service = AssistantService(FakeRepository([chunk]), provider, make_settings())

    with caplog.at_level(logging.INFO):
        answer = service.answer(
            AssistantQuestion(question="What technologies did Eddie use for Beacon?"),
            "127.0.0.1",
        )

    assert answer.answer == NO_ANSWER
    assert answer.sources == []
    assert "outcome=rejected reason=no_explicit_stack_statement" in caplog.text
    assert "kind=deterministic_stack outcome=attempt" not in caplog.text


def test_source_qualified_stack_list_is_accepted() -> None:
    chunk = marketing_studio_chunk()
    provider = FakeProvider(
        source_ids=[chunk.id],
        answer=MARKETING_STUDIO_STACK_QUOTE,
        evidence=[
            GroundingEvidence(source_id=chunk.id, quote=MARKETING_STUDIO_STACK_QUOTE)
        ],
    )
    service = AssistantService(FakeRepository([chunk]), provider, make_settings())

    answer = service.answer(
        AssistantQuestion(
            question="What technologies did Eddie use to build AI Marketing Studio?"
        ),
        "127.0.0.1",
    )

    assert answer.answer == MARKETING_STUDIO_STACK_QUOTE
    assert [source.path for source in answer.sources] == [
        "/projects/ai-marketing-studio"
    ]


def test_supported_implementation_claim_is_accepted() -> None:
    implementation_quote = "The application was implemented with React and FastAPI."
    chunk = make_chunk(
        content=implementation_quote,
    )
    provider = FakeProvider(
        source_ids=[chunk.id],
        answer=implementation_quote,
        evidence=[GroundingEvidence(source_id=chunk.id, quote=implementation_quote)],
    )
    service = AssistantService(FakeRepository([chunk]), provider, make_settings())

    answer = service.answer(
        AssistantQuestion(question="What technologies were implemented?"),
        "127.0.0.1",
    )

    assert answer.answer == implementation_quote
    assert answer.sources[0].path == "/projects/example"


def test_project_completion_claim_conflicts_with_development_status(
    caplog: pytest.LogCaptureFixture,
) -> None:
    chunk = marketing_studio_chunk()
    development_quote = "The project is in development."
    provider = FakeProvider(
        source_ids=[chunk.id],
        answer="AI Marketing Studio is complete and deployed.",
        evidence=[GroundingEvidence(source_id=chunk.id, quote=development_quote)],
    )
    service = AssistantService(FakeRepository([chunk]), provider, make_settings())

    with caplog.at_level(logging.INFO):
        answer = service.answer(
            AssistantQuestion(question="Is AI Marketing Studio complete?"),
            "127.0.0.1",
        )

    assert answer.answer == NO_ANSWER
    assert answer.sources == []
    assert "reason=" in caplog.text
    assert "project_status_conflict" in caplog.text
    assert "citation_evidence_valid=true" in caplog.text


def test_valid_citation_with_insufficient_stack_evidence_is_rejected(
    caplog: pytest.LogCaptureFixture,
) -> None:
    chunk = marketing_studio_chunk()
    provider = FakeProvider(
        source_ids=[chunk.id],
        answer="React, TypeScript, and FastAPI.",
        evidence=[
            GroundingEvidence(
                source_id=chunk.id, quote="The project is in development."
            )
        ],
    )
    service = AssistantService(FakeRepository([chunk]), provider, make_settings())

    with caplog.at_level(logging.INFO):
        answer = service.answer(
            AssistantQuestion(question="What technologies are listed?"),
            "127.0.0.1",
        )

    assert answer.answer == NO_ANSWER
    assert answer.sources == []
    assert "reason=low_term_coverage,unsupported_stack_item" in caplog.text
    assert "citation_evidence_valid=true" in caplog.text


def test_incorrect_use_assumption_gets_a_qualified_source_backed_answer() -> None:
    chunk = marketing_studio_chunk()
    implementation_limit_quote = (
        "the implementation repository is not included here, so feature completion "
        "and external integrations cannot be independently verified."
    )
    answer_text = (
        f"{MARKETING_STUDIO_STACK_QUOTE} The implementation repository is not "
        "included here, so feature completion and external integrations cannot "
        "be independently verified."
    )
    provider = FakeProvider(
        source_ids=[chunk.id],
        answer=answer_text,
        evidence=[
            GroundingEvidence(source_id=chunk.id, quote=MARKETING_STUDIO_STACK_QUOTE),
            GroundingEvidence(source_id=chunk.id, quote=implementation_limit_quote),
        ],
    )
    service = AssistantService(FakeRepository([chunk]), provider, make_settings())

    answer = service.answer(
        AssistantQuestion(
            question=(
                "Which technologies did Eddie actually use to build AI Marketing "
                "Studio?"
            )
        ),
        "127.0.0.1",
    )

    assert answer.answer == answer_text
    assert [source.path for source in answer.sources] == [
        "/projects/ai-marketing-studio"
    ]


def test_ai_marketing_stack_does_not_accept_an_unlisted_technology(
    caplog: pytest.LogCaptureFixture,
) -> None:
    source = "projects/ai-marketing-studio.md"
    knowledge_path = Path(__file__).resolve().parents[1] / "knowledge" / source
    document = load_markdown_document(
        source=source,
        content=knowledge_path.read_text(encoding="utf-8"),
        path="/projects/ai-marketing-studio",
    )
    [chunk] = split_into_chunks(document)
    evidence_quote = (
        "AI Marketing Studio is an AI-enabled marketing platform intended to help "
        "small businesses plan and draft marketing content. Its stated technology "
        "choices are React, TypeScript, FastAPI, PostgreSQL, SQLAlchemy, Alembic, "
        "and LLM APIs."
    )
    retrieved_chunk = RetrievedChunk(
        id=chunk.id,
        source=chunk.source,
        title=chunk.title,
        path=chunk.path,
        content=chunk.content,
        similarity=0.9,
    )
    provider = FakeProvider(
        source_ids=[chunk.id],
        answer=(
            "React, TypeScript, FastAPI, PostgreSQL, SQLAlchemy, Alembic, LLM APIs, "
            "and Django."
        ),
        evidence=[GroundingEvidence(source_id=chunk.id, quote=evidence_quote)],
    )
    service = AssistantService(
        FakeRepository([retrieved_chunk]), provider, make_settings()
    )

    with caplog.at_level(logging.INFO):
        answer = service.answer(
            AssistantQuestion(
                question="What technologies did Eddie use to build AI Marketing Studio?"
            ),
            "127.0.0.1",
        )

    assert answer.answer == NO_ANSWER
    assert answer.sources == []
    assert "reason=unsupported_stack_item" in caplog.text
    assert "unsupported_stack_item_count=1" in caplog.text
    assert "rejected_anchor_fingerprints=" in caplog.text


@pytest.mark.parametrize(
    ("answer_text", "source_text"),
    [
        ("A.I. supports the system.", "Artificial intelligence supports the system."),
        (
            "The API is documented.",
            "The application programming interface is documented.",
        ),
        (
            "REST supports the endpoint.",
            "Representational state transfer supports the endpoint.",
        ),
        (
            "LLMs answer questions.",
            "Large language models answer questions.",
        ),
        (
            "RAG improves retrieval.",
            "Retrieval-augmented generation improves retrieval.",
        ),
        ("SaaS serves customers.", "Software as a service serves customers."),
        ("SQL powers reports.", "Structured query language powers reports."),
    ],
)
def test_explicit_acronym_expansions_are_grounded(
    answer_text: str,
    source_text: str,
) -> None:
    repository = FakeRepository([make_chunk(content=source_text)])
    provider = FakeProvider(source_ids=["chunk-1"], answer=answer_text)
    service = AssistantService(repository, provider, make_settings())

    answer = service.answer(
        AssistantQuestion(question="What does the source say?"), "127.0.0.1"
    )

    assert answer.answer == answer_text
    assert answer.sources[0].path == "/projects/example"


def test_numeric_technology_versions_are_supported_only_when_quoted() -> None:
    source_text = "The project uses PostgreSQL 16 and GPT-4o."
    repository = FakeRepository([make_chunk(content=source_text)])
    provider = FakeProvider(
        source_ids=["chunk-1"],
        answer="The project uses PostgreSQL 16 and GPT-4o.",
    )
    service = AssistantService(repository, provider, make_settings())

    answer = service.answer(
        AssistantQuestion(question="What technology versions are listed?"),
        "127.0.0.1",
    )

    assert answer.answer == provider.answer
    assert answer.sources[0].path == "/projects/example"


def test_spanish_indefinite_article_is_not_numeric_evidence() -> None:
    repository = FakeRepository(
        [make_chunk(content="AI Marketing Studio is an application.")]
    )
    provider = FakeProvider(
        source_ids=["chunk-1"],
        answer="AI Marketing Studio es una aplicación.",
    )
    service = AssistantService(repository, provider, make_settings())

    answer = service.answer(
        AssistantQuestion(question="¿Qué es AI Marketing Studio?"), "127.0.0.1"
    )

    assert answer.answer == provider.answer
    assert answer.sources[0].path == "/projects/example"


def test_spanish_una_vez_without_support_is_rejected(
    caplog: pytest.LogCaptureFixture,
) -> None:
    repository = FakeRepository(
        [make_chunk(content="AI Marketing Studio se utiliza con frecuencia.")]
    )
    provider = FakeProvider(
        source_ids=["chunk-1"],
        answer="AI Marketing Studio se utiliza una vez.",
    )
    service = AssistantService(repository, provider, make_settings())

    with caplog.at_level(logging.INFO):
        answer = service.answer(
            AssistantQuestion(question="¿Con qué frecuencia se utiliza?"),
            "127.0.0.1",
        )

    assert answer.answer == NO_ANSWER
    assert answer.sources == []
    assert "reason=unsupported_numeric_or_acronym_claim" in caplog.text


def test_unsupported_acronym_is_reported_without_answer_text(
    caplog: pytest.LogCaptureFixture,
) -> None:
    answer_text = "The project is in development and uses XYZ."
    repository = FakeRepository([make_chunk()])
    provider = FakeProvider(source_ids=["chunk-1"], answer=answer_text)
    service = AssistantService(repository, provider, make_settings())

    with caplog.at_level(logging.INFO):
        answer = service.answer(
            AssistantQuestion(question="What is the status?"), "127.0.0.1"
        )

    assert answer.answer == NO_ANSWER
    assert "reason=unsupported_numeric_or_acronym_claim" in caplog.text
    assert "unsupported_anchor_count=1" in caplog.text
    assert answer_text not in caplog.text


def test_low_term_coverage_is_reported_without_answer_or_source_text(
    caplog: pytest.LogCaptureFixture,
) -> None:
    question_text = "What is the status?"
    answer_text = "Eddie is a celebrated visionary."
    source_content = "The project is in development."
    repository = FakeRepository([make_chunk(content=source_content)])
    provider = FakeProvider(source_ids=["chunk-1"], answer=answer_text)
    service = AssistantService(repository, provider, make_settings())

    with caplog.at_level(logging.INFO):
        answer = service.answer(AssistantQuestion(question=question_text), "127.0.0.1")

    assert answer.answer == NO_ANSWER
    assert "reason=low_term_coverage" in caplog.text
    assert "term_coverage=" in caplog.text
    assert question_text not in caplog.text
    assert answer_text not in caplog.text
    assert source_content not in caplog.text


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


def test_faithful_paraphrase_is_accepted_with_a_valid_citation() -> None:
    repository = FakeRepository(
        [
            make_chunk(
                content=(
                    "AI Marketing Studio's stated architecture direction is a "
                    "feature-first modular monolith."
                )
            )
        ]
    )
    provider = FakeProvider(
        source_ids=["chunk-1"],
        answer=(
            "AI Marketing Studio is planned as a modular monolith organized by feature."
        ),
    )
    service = AssistantService(repository, provider, make_settings())

    answer = service.answer(
        AssistantQuestion(question="What architecture is planned?"), "127.0.0.1"
    )

    assert answer.answer == provider.answer
    assert answer.sources[0].path == "/projects/example"


def test_answer_is_rejected_when_citation_evidence_is_not_from_its_source() -> None:
    repository = FakeRepository([make_chunk()])
    provider = FakeProvider(
        source_ids=["chunk-1"],
        answer="The project is in development.",
        evidence=[
            GroundingEvidence(
                source_id="chunk-1", quote="The project generated 100 customers."
            )
        ],
    )
    service = AssistantService(repository, provider, make_settings())

    answer = service.answer(
        AssistantQuestion(question="What is the status?"), "127.0.0.1"
    )

    assert answer.answer == NO_ANSWER
    assert answer.sources == []


def test_spanish_paraphrase_is_accepted_when_grounded_in_english_source() -> None:
    repository = FakeRepository(
        [
            make_chunk(
                content=(
                    "SmartDesk AI is an AI-enabled support-ticketing project "
                    "currently in development."
                )
            )
        ]
    )
    provider = FakeProvider(
        source_ids=["chunk-1"],
        answer="SmartDesk AI sigue en desarrollo.",
    )
    service = AssistantService(repository, provider, make_settings())

    answer = service.answer(
        AssistantQuestion(question="¿SmartDesk AI está terminado?"), "127.0.0.1"
    )

    assert answer.answer == provider.answer
    assert answer.sources[0].path == "/projects/example"


def test_synthesis_cites_each_supporting_source() -> None:
    first_chunk = make_chunk(
        content="AI Marketing Studio is intended to help small businesses."
    )
    second_chunk = RetrievedChunk(
        id="chunk-2",
        source="technical-expertise.md",
        title="Technical expertise",
        path="/expertise",
        content="The stated direction is a feature-first modular monolith.",
        similarity=0.88,
    )
    repository = FakeRepository([first_chunk, second_chunk])
    provider = FakeProvider(
        source_ids=["chunk-1", "chunk-2"],
        answer=(
            "AI Marketing Studio is intended for small businesses and is "
            "planned as a feature-first modular monolith."
        ),
    )
    service = AssistantService(repository, provider, make_settings())

    answer = service.answer(
        AssistantQuestion(question="What is the project and its architecture?"),
        "127.0.0.1",
    )

    assert answer.answer == provider.answer
    assert [source.path for source in answer.sources] == [
        "/projects/example",
        "/expertise",
    ]


def test_paraphrase_with_unsupported_numeric_claim_is_rejected() -> None:
    repository = FakeRepository([make_chunk(content="The project is in development.")])
    provider = FakeProvider(
        source_ids=["chunk-1"],
        answer="The project is in development and has 100 customers.",
    )
    service = AssistantService(repository, provider, make_settings())

    answer = service.answer(
        AssistantQuestion(question="What is the status?"), "127.0.0.1"
    )

    assert answer.answer == NO_ANSWER
    assert answer.sources == []


def test_spelled_out_unsupported_numbers_are_rejected() -> None:
    repository = FakeRepository([make_chunk(content="The project is in development.")])
    provider = FakeProvider(
        source_ids=["chunk-1"],
        answer="The project serves five customers.",
    )
    service = AssistantService(repository, provider, make_settings())

    answer = service.answer(
        AssistantQuestion(question="What is the status?"), "127.0.0.1"
    )

    assert answer.answer == NO_ANSWER
    assert answer.sources == []


def test_answer_cannot_reverse_an_explicitly_unclaimed_experience_fact(
    caplog: pytest.LogCaptureFixture,
) -> None:
    source = (
        "Eddie has personal and freelance software development projects. "
        "This portfolio does not claim a specific number of years in a software "
        "engineering job, employer, client outcome, or professional certification."
    )
    repository = FakeRepository([make_chunk(content=source)])
    provider = FakeProvider(
        source_ids=["chunk-1"],
        answer="Eddie has years of software engineering experience.",
    )
    service = AssistantService(repository, provider, make_settings())

    with caplog.at_level(logging.INFO):
        answer = service.answer(
            AssistantQuestion(question="How many years of experience?"), "127.0.0.1"
        )

    assert answer.answer == NO_ANSWER
    assert answer.sources == []
    assert "reason=experience_claim_conflict" in caplog.text


@pytest.mark.parametrize(
    ("answer_text", "failure_reason"),
    [
        (
            "Eddie has personal and freelance software development projects and "
            "worked at Google.",
            "unsupported_employment_claim",
        ),
        (
            "Eddie has personal and freelance software development projects and "
            "holds an AWS certification.",
            "unsupported_credential_claim",
        ),
    ],
)
def test_unverified_employment_and_credentials_are_rejected(
    answer_text: str,
    failure_reason: str,
    caplog: pytest.LogCaptureFixture,
) -> None:
    source = "professional-profile.md"
    knowledge_path = Path(__file__).resolve().parents[1] / "knowledge" / source
    content = knowledge_path.read_text(encoding="utf-8")
    document = load_markdown_document(
        source=source,
        content=content,
        path="/about",
    )
    [chunk] = split_into_chunks(document)
    retrieved_chunk = RetrievedChunk(
        id=chunk.id,
        source=chunk.source,
        title=chunk.title,
        path=chunk.path,
        content=chunk.content,
        similarity=0.9,
    )
    provider = FakeProvider(source_ids=[chunk.id], answer=answer_text)
    service = AssistantService(
        FakeRepository([retrieved_chunk]), provider, make_settings()
    )

    with caplog.at_level(logging.INFO):
        answer = service.answer(
            AssistantQuestion(question="What professional background does Eddie have?"),
            "127.0.0.1",
        )

    assert answer.answer == NO_ANSWER
    assert answer.sources == []
    assert failure_reason in caplog.text


def test_follow_up_retrieval_query_uses_bounded_prior_context() -> None:
    repository = FakeRepository([make_chunk()])
    provider = FakeProvider(source_ids=["chunk-1"])
    service = AssistantService(repository, provider, make_settings())
    question = AssistantQuestion(
        question="What about its architecture?",
        conversation=[
            {"role": "user", "content": "What is AI Marketing Studio?"},
            {
                "role": "assistant",
                "content": "It is planned as a feature-first modular monolith.",
            },
        ],
    )

    answer = service.answer(question, "127.0.0.1")

    assert answer.answer == "The project is in development."
    assert "What is AI Marketing Studio?" in provider.embedded_texts[0]
    assert "feature-first modular monolith" in provider.embedded_texts[0]
    assert provider.embedding_calls == 1
    assert provider.generation_calls == 1
    assert len(provider.generated_conversations[0]) == 2


def test_spanish_follow_up_retrieval_query_uses_conversation_topic() -> None:
    conversation = [
        ConversationMessage(role="user", content="¿Qué es AI Marketing Studio?"),
        ConversationMessage(
            role="assistant", content="Es un producto de marketing con IA."
        ),
    ]

    query = AssistantService._retrieval_query("¿Y su arquitectura?", conversation)

    assert "¿Qué es AI Marketing Studio?" in query
    assert "producto de marketing" in query


def test_conversation_history_is_bounded_by_message_count_and_characters() -> None:
    conversation = [
        ConversationMessage(role="user", content=f"message {index}")
        for index in range(8)
    ]

    bounded = AssistantService._bounded_conversation(conversation)

    assert len(bounded) == 6
    assert sum(len(message.content) for message in bounded) <= 2400
    assert bounded[-1].content.startswith("message 7")
    long_history = [
        ConversationMessage(role="user", content=f"message {index} " + ("x" * 800))
        for index in range(8)
    ]
    bounded_long_history = AssistantService._bounded_conversation(long_history)
    assert sum(len(message.content) for message in bounded_long_history) <= 2400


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
