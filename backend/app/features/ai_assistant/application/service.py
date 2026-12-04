import hmac
import logging
import re
import unicodedata
from dataclasses import dataclass
from datetime import UTC, datetime
from hashlib import sha256

from app.core.config import Settings
from app.features.ai_assistant.application.contracts import (
    AssistantProvider,
    AssistantProviderUnavailable,
    AssistantRepository,
    RetrievedChunk,
    UsageLimitExceeded,
)
from app.features.ai_assistant.schemas import (
    AssistantAnswer,
    AssistantQuestion,
    ConversationMessage,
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
_FOLLOW_UP_PATTERN = re.compile(
    r"\b(?:it|its|they|them|their|this|that|these|those|he|his|she|her|there|"
    r"also|and|what about|how about|why|what else|tell me more|"
    r"can you explain|could you explain|su|sus|lo|la|los|las|este|esta|eso|"
    r"esa|ellos|ellas|tambien|también|qué pasa con|qué hay de)\b",
    re.IGNORECASE,
)
_GROUNDING_STOP_WORDS = {
    "a",
    "about",
    "an",
    "and",
    "are",
    "as",
    "at",
    "al",
    "be",
    "by",
    "con",
    "de",
    "del",
    "does",
    "el",
    "en",
    "es",
    "esta",
    "este",
    "for",
    "from",
    "has",
    "have",
    "how",
    "in",
    "is",
    "it",
    "la",
    "las",
    "lo",
    "los",
    "of",
    "on",
    "or",
    "para",
    "por",
    "que",
    "sigue",
    "that",
    "the",
    "their",
    "this",
    "to",
    "un",
    "una",
    "was",
    "what",
    "which",
    "with",
    "y",
}
_GROUNDING_TRANSLATIONS = {
    "arquitectura": "architecture",
    "aplicacion": "application",
    "completada": "completed",
    "completado": "completed",
    "desarrollo": "development",
    "empresas": "businesses",
    "especializacion": "specialization",
    "ingenieria": "engineering",
    "maestria": "master",
    "monolito": "monolith",
    "noviembre": "november",
    "pequenas": "small",
    "planificar": "plan",
    "proyecto": "project",
    "proyectos": "projects",
    "publicar": "publish",
    "tecnologia": "technology",
    "tecnologias": "technologies",
}
_NUMBER_WORDS = re.compile(
    r"\b(?:zero|one|two|three|four|five|six|seven|eight|nine|ten|"
    r"eleven|twelve|thirteen|fourteen|fifteen|sixteen|seventeen|"
    r"eighteen|nineteen|twenty|hundred|thousand|million|billion|"
    r"uno|dos|tres|cuatro|cinco|seis|siete|ocho|nueve|diez|"
    r"cien|mil|millon|millones)\b"
)
_SPANISH_ONCE = re.compile(r"\buna\s+vez(?:es)?\b")
MAX_CONVERSATION_MESSAGES = 6
MAX_CONVERSATION_CHARACTERS = 2400
MIN_GROUNDING_TERM_COVERAGE = 0.45


@dataclass(frozen=True)
class _GroundingResult:
    failed_checks: tuple[str, ...]
    term_coverage: float
    unsupported_anchor_count: int

    @property
    def is_grounded(self) -> bool:
        return not self.failed_checks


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

        conversation = self._bounded_conversation(question.conversation)
        retrieval_query = self._retrieval_query(question.question, conversation)
        embedded_question = self.provider.embed(retrieval_query)
        self.repository.record_usage(
            usage_date, client_hash, embedded_question.prompt_tokens, 0
        )

        retrieved_chunks = self.repository.retrieve(
            embedded_question.vector,
            self.settings.retrieval_limit,
            self.settings.embedding_model,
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
            conversation,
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
        cited_ids = list(dict.fromkeys(generated.source_ids))
        evidence_by_id: dict[str, list[str]] = {}
        invalid_evidence = False
        cited_id_set = set(cited_ids)
        for evidence in generated.evidence:
            chunk = chunks_by_id.get(evidence.source_id)
            quote = evidence.quote.strip()
            if (
                chunk is None
                or evidence.source_id not in cited_id_set
                or not self._is_verbatim_evidence(quote, chunk.content)
            ):
                invalid_evidence = True
                continue
            evidence_by_id.setdefault(evidence.source_id, []).append(quote)

        supporting_chunks = [
            chunks_by_id[source_id]
            for source_id in cited_ids
            if source_id in chunks_by_id and evidence_by_id.get(source_id)
        ]
        has_evidence_for_every_citation = (
            bool(cited_ids)
            and len(supporting_chunks) == len(cited_ids)
            and not invalid_evidence
        )
        if not has_evidence_for_every_citation:
            if not answer_text:
                reason = "empty_generated_answer"
            elif not generated.source_ids:
                reason = "missing_citations"
            elif not supporting_chunks:
                reason = "no_retrieved_source_cited"
            elif not has_evidence_for_every_citation:
                reason = "missing_or_invalid_source_evidence"
            else:
                reason = "answer_not_supported_by_cited_sources"
            logger.info(
                "Assistant fallback: reason=%s retrieved_chunks=%d "
                "relevant_chunks=%d generated_citations=%d",
                reason,
                len(retrieved_chunks),
                len(relevant_chunks),
                len(generated.source_ids),
            )
            return AssistantAnswer(answer=NO_ANSWER, sources=[])

        if not answer_text:
            logger.info(
                "Assistant fallback: reason=empty_generated_answer "
                "retrieved_chunks=%d relevant_chunks=%d generated_citations=%d",
                len(retrieved_chunks),
                len(relevant_chunks),
                len(generated.source_ids),
            )
            return AssistantAnswer(answer=NO_ANSWER, sources=[])

        grounding = self._is_grounded(answer_text, supporting_chunks, evidence_by_id)
        if not grounding.is_grounded:
            logger.info(
                "Assistant fallback: reason=%s term_coverage=%.3f "
                "unsupported_anchor_count=%d retrieved_chunks=%d "
                "relevant_chunks=%d generated_citations=%d",
                ",".join(grounding.failed_checks),
                grounding.term_coverage,
                grounding.unsupported_anchor_count,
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
    def _bounded_conversation(
        conversation: list[ConversationMessage],
    ) -> list[ConversationMessage]:
        bounded: list[ConversationMessage] = []
        remaining_characters = MAX_CONVERSATION_CHARACTERS
        for message in reversed(conversation[-MAX_CONVERSATION_MESSAGES:]):
            if remaining_characters <= 0:
                break
            content = message.content[:remaining_characters]
            bounded.append(ConversationMessage(role=message.role, content=content))
            remaining_characters -= len(content)
        return list(reversed(bounded))

    @staticmethod
    def _retrieval_query(question: str, conversation: list[ConversationMessage]) -> str:
        if not conversation or not _FOLLOW_UP_PATTERN.search(question):
            return question

        prior_question = next(
            (
                message.content
                for message in reversed(conversation)
                if message.role == "user"
            ),
            None,
        )
        if not prior_question:
            return question
        prior_answer = next(
            (
                message.content
                for message in reversed(conversation)
                if message.role == "assistant"
            ),
            None,
        )
        context = f"Related conversation topic: {prior_question[:300]}"
        if prior_answer:
            context += f"\nPrior answer: {prior_answer[:300]}"
        return f"{question}\n{context}"

    @staticmethod
    def _is_grounded(
        answer: str,
        cited_chunks: list[RetrievedChunk],
        evidence_by_id: dict[str, list[str]],
    ) -> _GroundingResult:
        if not answer:
            return _GroundingResult(
                failed_checks=("low_term_coverage",),
                term_coverage=0.0,
                unsupported_anchor_count=0,
            )

        source_text = " ".join(chunk.content for chunk in cited_chunks).casefold()
        evidence_text = " ".join(
            quote
            for chunk in cited_chunks
            for quote in evidence_by_id.get(chunk.id, [])
        )
        answer_terms = AssistantService._grounding_terms(answer)
        source_terms = AssistantService._grounding_terms(evidence_text)
        if not answer_terms:
            coverage = 0.0
        else:
            coverage = len(answer_terms & source_terms) / len(answer_terms)
        normalized_evidence = (
            unicodedata.normalize("NFKD", evidence_text.casefold())
            .encode("ascii", "ignore")
            .decode("ascii")
        )
        numeric_anchors = re.findall(
            r"\b\d+(?:[.,]\d+)*(?:%|[a-z]+)?\b", answer.casefold()
        )
        normalized_answer = (
            unicodedata.normalize("NFKD", answer.casefold())
            .encode("ascii", "ignore")
            .decode("ascii")
        )
        numeric_anchors.extend(_NUMBER_WORDS.findall(normalized_answer))
        numeric_anchors.extend(_SPANISH_ONCE.findall(normalized_answer))
        acronym_anchors = re.findall(r"\b[A-Z][A-Z0-9]{1,}\b", answer)
        unsupported_anchor_count = sum(
            anchor.casefold() not in normalized_evidence
            for anchor in numeric_anchors + acronym_anchors
        )
        contradicts_explicitly_missing_experience = (
            re.search(r"\bdoes not claim a specific number of years\b", source_text)
            and re.search(r"\byears?\b", answer.casefold())
            and not re.search(
                r"\b(?:does not claim|doesn't claim|no specific number)\b",
                answer.casefold(),
            )
        )
        failed_checks = []
        if coverage < MIN_GROUNDING_TERM_COVERAGE:
            failed_checks.append("low_term_coverage")
        if unsupported_anchor_count:
            failed_checks.append("unsupported_numeric_or_acronym_claim")
        if contradicts_explicitly_missing_experience:
            failed_checks.append("experience_claim_conflict")
        return _GroundingResult(
            failed_checks=tuple(failed_checks),
            term_coverage=coverage,
            unsupported_anchor_count=unsupported_anchor_count,
        )

    @staticmethod
    def _is_verbatim_evidence(quote: str, source: str) -> bool:
        normalized_quote = " ".join(quote.split())
        normalized_source = " ".join(source.split())
        return bool(normalized_quote) and normalized_quote in normalized_source

    @staticmethod
    def _grounding_terms(text: str) -> set[str]:
        normalized = (
            unicodedata.normalize("NFKD", text.casefold())
            .encode("ascii", "ignore")
            .decode("ascii")
        )
        return {
            _GROUNDING_TRANSLATIONS.get(term, term)
            for term in re.findall(r"[a-z0-9]+", normalized)
            if term not in _GROUNDING_STOP_WORDS
        }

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
