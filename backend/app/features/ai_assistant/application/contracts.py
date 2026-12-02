from dataclasses import dataclass
from datetime import date
from typing import Protocol

from app.features.ai_assistant.chunking import KnowledgeChunkData
from app.features.ai_assistant.schemas import ConversationMessage


@dataclass(frozen=True)
class RetrievedChunk:
    id: str
    source: str
    title: str
    path: str
    content: str
    similarity: float


@dataclass(frozen=True)
class GroundingEvidence:
    source_id: str
    quote: str


@dataclass(frozen=True)
class GeneratedAnswer:
    answer: str
    source_ids: list[str]
    evidence: list[GroundingEvidence]
    prompt_tokens: int
    completion_tokens: int


@dataclass(frozen=True)
class EmbeddedText:
    vector: list[float]
    prompt_tokens: int


@dataclass(frozen=True)
class EmbeddingBatch:
    vectors: list[list[float]]
    prompt_tokens: int


class AssistantRepository(Protocol):
    def reserve_request(
        self,
        usage_date: date,
        client_hash: str,
        client_limit: int,
        total_limit: int,
    ) -> bool: ...

    def retrieve(
        self, embedding: list[float], limit: int, embedding_model: str
    ) -> list[RetrievedChunk]: ...

    def record_usage(
        self,
        usage_date: date,
        client_hash: str,
        prompt_tokens: int,
        completion_tokens: int,
    ) -> None: ...


class AssistantProvider(Protocol):
    @property
    def is_configured(self) -> bool: ...

    def embed(self, text: str) -> EmbeddedText: ...

    def generate(
        self,
        question: str,
        conversation: list[ConversationMessage],
        context: list[RetrievedChunk],
        max_output_tokens: int,
    ) -> GeneratedAnswer: ...


class KnowledgeEmbeddingProvider(Protocol):
    def embed_many(self, texts: list[str]) -> EmbeddingBatch: ...


class KnowledgeIngestionRepository(Protocol):
    def replace_all_chunks(
        self,
        chunks: list[KnowledgeChunkData],
        embeddings: list[list[float]],
        embedding_model: str,
    ) -> None: ...


class UsageLimitExceeded(Exception):
    pass


class AssistantProviderUnavailable(Exception):
    pass
