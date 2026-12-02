import hmac
import logging
import re
from datetime import UTC, datetime
from hashlib import sha256

from app.core.config import Settings
from app.features.ai_assistant.application.contracts import (
    AssistantProvider,
    AssistantProviderUnavailable,
    AssistantRepository,
    UsageLimitExceeded,
)
from app.features.ai_assistant.schemas import (
    AssistantAnswer,
    AssistantQuestion,
    SourceReference,
)

NO_ANSWER = "I couldn't verify an answer from the available portfolio information."

logger = logging.getLogger(__name__)

_ENGLISH_GREETINGS = {
    "hi",
    "hello",
    "hey",
    "good morning",
    "good afternoon",
    "good evening",
}
_SPANISH_GREETINGS = {
    "hola",
    "buenos dias",
    "buenas tardes",
    "buenas noches",
}


class AssistantService:
    def __init__(
        self,
        repository: AssistantRepository,
        provider: AssistantProvider,
        settings: Settings,
    ) -> None:
        self.repository = repository
        self.provider = provider
        self.settings = settings

    def answer(
        self, question: AssistantQuestion, client_address: str
    ) -> AssistantAnswer:
        if not self.provider.is_configured:
            raise AssistantProviderUnavailable(
                "The assistant is not configured with an AI provider."
            )
        usage_date = datetime.now(UTC).date()
        client_hash = hmac.new(
            self.settings.rate_limit_hash_secret.get_secret_value().encode(),
            client_address.encode(),
            sha256,
        ).hexdigest()

        request_reserved = self.repository.reserve_request(
            usage_date,
            client_hash,
            self.settings.max_daily_requests_per_client,
            self.settings.max_daily_requests_total,
        )
        if not request_reserved:
            raise UsageLimitExceeded

        greeting = self._greeting_response(question.question)
        if greeting:
            logger.info("Assistant handled a greeting without retrieval.")
            return AssistantAnswer(answer=greeting, sources=[])

        embedded_question = self.provider.embed(question.question)
        self.repository.record_usage(
            usage_date, client_hash, embedded_question.prompt_tokens, 0
        )

        retrieved_chunks = self.repository.retrieve(
            embedded_question.vector, self.settings.retrieval_limit
        )
        relevant_chunks = [
            chunk
            for chunk in retrieved_chunks
            if chunk.similarity >= self.settings.min_similarity_score
        ]
        logger.info(
            "Assistant retrieval completed: retrieved_chunks=%d "
            "relevant_chunks=%d threshold=%.4f similarity_scores=%s",
            len(retrieved_chunks),
            len(relevant_chunks),
            self.settings.min_similarity_score,
            [round(chunk.similarity, 4) for chunk in retrieved_chunks],
        )
        if not relevant_chunks:
            reason = (
                "no_chunks_retrieved"
                if not retrieved_chunks
                else "below_similarity_threshold"
            )
            logger.info("Assistant fallback: reason=%s", reason)
            return AssistantAnswer(answer=NO_ANSWER, sources=[])

        generated = self.provider.generate(
            question.question,
            question.conversation,
            relevant_chunks,
            self.settings.max_output_tokens,
        )
        self.repository.record_usage(
            usage_date,
            client_hash,
            generated.prompt_tokens,
            generated.completion_tokens,
        )

        chunks_by_id = {chunk.id: chunk for chunk in relevant_chunks}
        answer_text = generated.answer.strip()
        normalized_answer = " ".join(answer_text.split())
        supporting_chunks = [
            chunks_by_id[source_id]
            for source_id in generated.source_ids
            if source_id in chunks_by_id
            and normalized_answer
            and normalized_answer in " ".join(chunks_by_id[source_id].content.split())
        ]
        if not supporting_chunks:
            if not answer_text:
                reason = "empty_generated_answer"
            elif not generated.source_ids:
                reason = "missing_citations"
            elif not any(
                source_id in chunks_by_id for source_id in generated.source_ids
            ):
                reason = "no_retrieved_source_cited"
            else:
                reason = "answer_not_verbatim_in_cited_source"
            logger.info(
                "Assistant fallback: reason=%s retrieved_chunks=%d "
                "relevant_chunks=%d generated_citations=%d",
                reason,
                len(retrieved_chunks),
                len(relevant_chunks),
                len(generated.source_ids),
            )
            return AssistantAnswer(answer=NO_ANSWER, sources=[])

        cited_sources: list[SourceReference] = []
        seen_paths: set[str] = set()
        for chunk in supporting_chunks:
            if chunk.path not in seen_paths:
                cited_sources.append(
                    SourceReference(title=chunk.title, path=chunk.path)
                )
                seen_paths.add(chunk.path)

        return AssistantAnswer(answer=answer_text, sources=cited_sources)

    @staticmethod
    def _greeting_response(question: str) -> str | None:
        normalized = re.sub(r"[^\w\s]", " ", question.casefold())
        normalized = " ".join(normalized.split())
        if normalized in _ENGLISH_GREETINGS:
            return (
                "Hi! Ask me about Eddie's portfolio, projects, or technical expertise."
            )
        if normalized in _SPANISH_GREETINGS:
            return (
                "¡Hola! Puedes preguntarme sobre el portafolio, los proyectos "
                "o los conocimientos técnicos."
            )
        return None
