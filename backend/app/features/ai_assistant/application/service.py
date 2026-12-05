import hmac
import logging
import re
import unicodedata
from dataclasses import dataclass
from datetime import UTC, datetime
from hashlib import sha256
from time import perf_counter
from uuid import uuid4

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
_ACRONYM_EXPANSIONS = {
    "ai": ("artificial intelligence",),
    "api": ("application programming interface", "application programming interfaces"),
    "llm": ("large language model", "large language models"),
    "rag": ("retrieval augmented generation",),
    "rest": ("representational state transfer",),
    "saas": ("software as a service",),
    "sql": ("structured query language",),
}
_ACRONYM_PLURALS = {"ai": "ais", "api": "apis", "llm": "llms", "sql": "sqls"}
_STACK_QUESTION_PATTERN = re.compile(
    r"\b(?:tech(?:nology|nologies)|stack|frameworks?|libraries|"
    r"programming languages|languages|tools)\b",
    re.IGNORECASE,
)
_EXPLICIT_STACK_QUESTION_PATTERN = re.compile(
    r"\b(?:what|which|list|name|identify|tell me|que|cuales|enumera)\b"
    r".{0,120}\b(?:technolog(?:y|ies)|tech stack|stack|frameworks?|"
    r"libraries|programming languages|tools)\b",
    re.IGNORECASE,
)
_TECH_STACK_STATEMENT_PATTERN = re.compile(
    r"\b(?:(?:(?:stated|planned|proposed|selected|intended)\s+)?"
    r"(?:technology|tech)\s+(?:choices?|stack|selection)|stack)\s*"
    r"(?:are|is|include|includes|:)\s*(?P<stack_items>[^.!?]+)"
    r"|\b(?:technologies|frameworks?|libraries|programming languages|tools)\s+"
    r"(?:are|include|includes|:)\s*(?P<category_items>[^.!?]+)"
    r"|\b(?:built|implemented|developed|created)\s+(?:with|using)\s*"
    r"(?P<built_items>[^.!?]+)"
    r"|\b(?:uses?|used)\s+(?P<uses_items>[^.!?]+)",
    re.IGNORECASE,
)
_EMPLOYMENT_CLAIM_PATTERN = re.compile(
    r"\b(?:worked|employed|interned|joined)\s+(?:at|for|by)\s+"
    r"(?P<employer>[A-Z][A-Za-z0-9&.-]*(?:\s+[A-Z][A-Za-z0-9&.-]*){0,3})"
)
_CREDENTIAL_CLAIM_PATTERN = re.compile(
    r"\b(?:has|holds?|earned|obtained|received|is)\b.{0,40}"
    r"\b(?:certified|certification|credential|license|licensure)\b",
    re.IGNORECASE,
)
_CREDENTIAL_NEGATION_PATTERN = re.compile(
    r"\b(?:no|not|never|without|does not|doesn't)\b.{0,40}"
    r"\b(?:certified|certification|credential|license|licensure)\b",
    re.IGNORECASE,
)
_PROJECT_COMPLETION_CLAIM_PATTERN = re.compile(
    r"\b(?:project|platform|application|ai marketing studio)\s+"
    r"(?:(?:is|was|has been|has)\s+(?:already\s+|fully\s+|successfully\s+)?"
    r"(?:complete(?:d)?|finished|implemented|launched|deployed|released|live|"
    r"production[- ]ready)|(?:has|was)\s+(?:already\s+|fully\s+)?"
    r"(?:completed|finished|implemented|launched|deployed|released))\b"
    r"|\b(?:all|planned|project)\s+features?\s+"
    r"(?:are|were|have been)\s+(?:complete(?:d)?|implemented|launched|deployed)\b"
    r"|\b(?:completed|finished|implemented|launched|deployed|released)\s+"
    r"(?:the\s+)?(?:project|platform|application)\b",
    re.IGNORECASE,
)
MAX_CONVERSATION_MESSAGES = 6
MAX_CONVERSATION_CHARACTERS = 2400
MIN_GROUNDING_TERM_COVERAGE = 0.45


@dataclass(frozen=True)
class _GroundingResult:
    failed_checks: tuple[str, ...]
    term_coverage: float
    unsupported_anchor_count: int
    unsupported_stack_item_count: int = 0
    unsupported_stack_framing_count: int = 0
    rejected_anchor_fingerprints: tuple[str, ...] = ()

    @property
    def is_grounded(self) -> bool:
        return not self.failed_checks


@dataclass(frozen=True)
class _StackAnswerRecovery:
    answer: str | None
    chunk: RetrievedChunk | None
    evidence_quote: str | None
    rejection_reason: str | None
    project_candidate_count: int = 0
    stack_statement_count: int = 0

    @property
    def is_candidate(self) -> bool:
        return (
            self.answer is not None
            and self.chunk is not None
            and self.evidence_quote is not None
            and self.rejection_reason is None
        )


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
        self,
        question: AssistantQuestion,
        client_address: str,
        request_id: str | None = None,
    ) -> AssistantAnswer:
        request_id = request_id or uuid4().hex
        request_started = perf_counter()
        if not self.provider.is_configured:
            logger.warning(
                "Assistant request rejected: request_id=%s reason=provider_unavailable",
                request_id,
            )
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
            logger.info(
                "Assistant request rejected: request_id=%s reason=usage_limit",
                request_id,
            )
            raise UsageLimitExceeded

        greeting = self._greeting_response(question.question)
        if greeting:
            logger.info(
                "Assistant handled greeting: request_id=%s total_duration_ms=%.2f",
                request_id,
                (perf_counter() - request_started) * 1000,
            )
            return AssistantAnswer(answer=greeting, sources=[])

        conversation = self._bounded_conversation(question.conversation)
        retrieval_query = self._retrieval_query(question.question, conversation)
        embedding_started = perf_counter()
        try:
            embedded_question = self.provider.embed(retrieval_query)
        except AssistantProviderUnavailable:
            logger.warning(
                "Assistant embedding failed: request_id=%s "
                "duration_ms=%.2f total_duration_ms=%.2f",
                request_id,
                (perf_counter() - embedding_started) * 1000,
                (perf_counter() - request_started) * 1000,
            )
            raise
        embedding_duration_ms = (perf_counter() - embedding_started) * 1000
        self.repository.record_usage(
            usage_date, client_hash, embedded_question.prompt_tokens, 0
        )

        search_started = perf_counter()
        retrieved_chunks = self.repository.retrieve(
            embedded_question.vector,
            self.settings.retrieval_limit,
            self.settings.embedding_model,
        )
        vector_search_duration_ms = (perf_counter() - search_started) * 1000
        retrieval_duration_ms = embedding_duration_ms + vector_search_duration_ms
        relevant_chunks = [
            chunk
            for chunk in retrieved_chunks
            if chunk.similarity >= self.settings.min_similarity_score
        ]
        logger.info(
            "Assistant retrieval completed: request_id=%s retrieved_chunks=%d "
            "relevant_chunks=%d threshold=%.4f similarity_scores=%s "
            "retrieved_document_ids=%s embedding_duration_ms=%.2f "
            "vector_search_duration_ms=%.2f retrieval_duration_ms=%.2f "
            "embedding_prompt_tokens=%d",
            request_id,
            len(retrieved_chunks),
            len(relevant_chunks),
            self.settings.min_similarity_score,
            [round(chunk.similarity, 4) for chunk in retrieved_chunks],
            [chunk.id for chunk in retrieved_chunks],
            embedding_duration_ms,
            vector_search_duration_ms,
            retrieval_duration_ms,
            embedded_question.prompt_tokens,
        )
        if not relevant_chunks:
            reason = (
                "no_chunks_retrieved"
                if not retrieved_chunks
                else "below_similarity_threshold"
            )
            logger.info(
                "Assistant fallback: request_id=%s reason=%s "
                "retrieval_duration_ms=%.2f total_duration_ms=%.2f "
                "embedding_prompt_tokens=%d",
                request_id,
                reason,
                retrieval_duration_ms,
                (perf_counter() - request_started) * 1000,
                embedded_question.prompt_tokens,
            )
            return AssistantAnswer(answer=NO_ANSWER, sources=[])

        generation_started = perf_counter()
        try:
            generated = self.provider.generate(
                question.question,
                conversation,
                relevant_chunks,
                self.settings.max_output_tokens,
            )
        except AssistantProviderUnavailable:
            logger.warning(
                "Assistant generation failed: request_id=%s "
                "duration_ms=%.2f retrieval_duration_ms=%.2f",
                request_id,
                (perf_counter() - generation_started) * 1000,
                retrieval_duration_ms,
            )
            raise
        generation_duration_ms = (perf_counter() - generation_started) * 1000
        self.repository.record_usage(
            usage_date,
            client_hash,
            generated.prompt_tokens,
            generated.completion_tokens,
        )

        chunks_by_id = {chunk.id: chunk for chunk in relevant_chunks}
        answer_text = generated.answer.strip()
        validation_started = perf_counter()
        cited_ids = list(dict.fromkeys(generated.source_ids))
        evidence_by_id: dict[str, list[str]] = {}
        invalid_evidence = False
        invalid_evidence_count = 0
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
                invalid_evidence_count += 1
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
            validation_duration_ms = (perf_counter() - validation_started) * 1000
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
                "Assistant fallback: request_id=%s reason=%s "
                "retrieved_chunks=%d relevant_chunks=%d generated_citations=%d "
                "citation_evidence_valid=false invalid_evidence_count=%d "
                "validation_duration_ms=%.2f generation_duration_ms=%.2f "
                "retrieval_duration_ms=%.2f embedding_prompt_tokens=%d "
                "generation_prompt_tokens=%d generation_completion_tokens=%d "
                "total_duration_ms=%.2f",
                request_id,
                reason,
                len(retrieved_chunks),
                len(relevant_chunks),
                len(generated.source_ids),
                invalid_evidence_count,
                validation_duration_ms,
                generation_duration_ms,
                retrieval_duration_ms,
                embedded_question.prompt_tokens,
                generated.prompt_tokens,
                generated.completion_tokens,
                (perf_counter() - request_started) * 1000,
            )
            return AssistantAnswer(answer=NO_ANSWER, sources=[])

        if not answer_text:
            validation_duration_ms = (perf_counter() - validation_started) * 1000
            logger.info(
                "Assistant fallback: request_id=%s reason=empty_generated_answer "
                "retrieved_chunks=%d relevant_chunks=%d generated_citations=%d "
                "citation_evidence_valid=true validation_duration_ms=%.2f "
                "generation_duration_ms=%.2f retrieval_duration_ms=%.2f "
                "embedding_prompt_tokens=%d generation_prompt_tokens=%d "
                "generation_completion_tokens=%d total_duration_ms=%.2f",
                request_id,
                len(retrieved_chunks),
                len(relevant_chunks),
                len(generated.source_ids),
                validation_duration_ms,
                generation_duration_ms,
                retrieval_duration_ms,
                embedded_question.prompt_tokens,
                generated.prompt_tokens,
                generated.completion_tokens,
                (perf_counter() - request_started) * 1000,
            )
            return AssistantAnswer(answer=NO_ANSWER, sources=[])

        grounding = self._is_grounded(
            answer_text,
            supporting_chunks,
            evidence_by_id,
            question.question,
        )
        validation_duration_ms = (perf_counter() - validation_started) * 1000
        if (
            not grounding.is_grounded
            and grounding.failed_checks == ("unsupported_stack_framing",)
            and self._is_explicit_stack_question(question.question)
        ):
            logger.info(
                "Assistant recovery: request_id=%s kind=deterministic_stack "
                "outcome=eligibility_check reason=unsupported_stack_framing",
                request_id,
            )
            recovery = self._recover_stack_answer(
                question.question,
                relevant_chunks,
                supporting_chunks,
                evidence_by_id,
            )
            recovery_rejection_reason = recovery.rejection_reason
            recovery_validation_checks: tuple[str, ...] = ()
            if recovery.is_candidate:
                logger.info(
                    "Assistant recovery: request_id=%s "
                    "kind=deterministic_stack outcome=attempt "
                    "reason=validated_source_stack_statement "
                    "project_candidate_count=%d stack_statement_count=%d",
                    request_id,
                    recovery.project_candidate_count,
                    recovery.stack_statement_count,
                )
                recovery_chunk = recovery.chunk
                recovery_quote = recovery.evidence_quote
                recovery_answer = recovery.answer
                if (
                    recovery_chunk is None
                    or recovery_quote is None
                    or recovery_answer is None
                ):
                    recovery_rejection_reason = "incomplete_recovery_candidate"
                elif not (
                    recovery_quote in evidence_by_id.get(recovery_chunk.id, [])
                    and self._is_verbatim_evidence(
                        recovery_quote, recovery_chunk.content
                    )
                    and self._is_verbatim_evidence(recovery_answer, recovery_quote)
                ):
                    recovery_rejection_reason = "recovered_citation_invalid"
                else:
                    recovered_evidence_by_id = {recovery_chunk.id: [recovery_quote]}
                    recovered_grounding = self._is_grounded(
                        recovery_answer,
                        [recovery_chunk],
                        recovered_evidence_by_id,
                        question.question,
                    )
                    if recovered_grounding.is_grounded:
                        answer_text = recovery_answer
                        supporting_chunks = [recovery_chunk]
                        evidence_by_id = recovered_evidence_by_id
                        grounding = recovered_grounding
                        logger.info(
                            "Assistant recovery: request_id=%s "
                            "kind=deterministic_stack outcome=success "
                            "reason=validated_source_statement "
                            "recovered_sources=1 term_coverage=%.3f",
                            request_id,
                            grounding.term_coverage,
                        )
                    else:
                        recovery_rejection_reason = "recovered_answer_failed_grounding"
                        recovery_validation_checks = recovered_grounding.failed_checks
            elif recovery_rejection_reason is None:
                recovery_rejection_reason = "incomplete_recovery_candidate"
            if recovery_rejection_reason is not None:
                logger.info(
                    "Assistant recovery: request_id=%s "
                    "kind=deterministic_stack outcome=rejected reason=%s "
                    "project_candidate_count=%d stack_statement_count=%d "
                    "validation_checks=%s",
                    request_id,
                    recovery_rejection_reason,
                    recovery.project_candidate_count,
                    recovery.stack_statement_count,
                    ",".join(recovery_validation_checks),
                )
            validation_duration_ms = (perf_counter() - validation_started) * 1000

        if not grounding.is_grounded:
            logger.info(
                "Assistant fallback: reason=%s term_coverage=%.3f "
                "unsupported_anchor_count=%d unsupported_stack_item_count=%d "
                "unsupported_stack_framing_count=%d "
                "rejected_anchor_fingerprints=%s retrieved_chunks=%d "
                "relevant_chunks=%d generated_citations=%d "
                "citation_evidence_valid=true validation_duration_ms=%.2f "
                "generation_duration_ms=%.2f retrieval_duration_ms=%.2f "
                "embedding_prompt_tokens=%d generation_prompt_tokens=%d "
                "generation_completion_tokens=%d total_duration_ms=%.2f",
                ",".join(grounding.failed_checks),
                grounding.term_coverage,
                grounding.unsupported_anchor_count,
                grounding.unsupported_stack_item_count,
                grounding.unsupported_stack_framing_count,
                list(grounding.rejected_anchor_fingerprints),
                len(retrieved_chunks),
                len(relevant_chunks),
                len(generated.source_ids),
                validation_duration_ms,
                generation_duration_ms,
                retrieval_duration_ms,
                embedded_question.prompt_tokens,
                generated.prompt_tokens,
                generated.completion_tokens,
                (perf_counter() - request_started) * 1000,
            )
            return AssistantAnswer(answer=NO_ANSWER, sources=[])

        logger.info(
            "Assistant answer validated: request_id=%s retrieved_chunks=%d "
            "relevant_chunks=%d generated_citations=%d "
            "citation_evidence_valid=true validation_duration_ms=%.2f "
            "generation_duration_ms=%.2f retrieval_duration_ms=%.2f "
            "embedding_prompt_tokens=%d generation_prompt_tokens=%d "
            "generation_completion_tokens=%d total_duration_ms=%.2f",
            request_id,
            len(retrieved_chunks),
            len(relevant_chunks),
            len(generated.source_ids),
            validation_duration_ms,
            generation_duration_ms,
            retrieval_duration_ms,
            embedded_question.prompt_tokens,
            generated.prompt_tokens,
            generated.completion_tokens,
            (perf_counter() - request_started) * 1000,
        )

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

    def _is_grounded(
        self,
        answer: str,
        cited_chunks: list[RetrievedChunk],
        evidence_by_id: dict[str, list[str]],
        question: str,
    ) -> _GroundingResult:
        if not answer:
            return _GroundingResult(
                failed_checks=("low_term_coverage",),
                term_coverage=0.0,
                unsupported_anchor_count=0,
            )

        source_text = " ".join(
            f"{chunk.title} {chunk.content}" for chunk in cited_chunks
        ).casefold()
        evidence_quotes = [
            quote
            for chunk in cited_chunks
            for quote in evidence_by_id.get(chunk.id, [])
        ]
        evidence_text = " ".join(evidence_quotes)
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
        acronym_anchors = AssistantService._acronym_anchors(answer)
        unsupported_anchors = [
            ("numeric", anchor)
            for anchor in numeric_anchors
            if anchor.casefold() not in normalized_evidence
        ]
        unsupported_anchors.extend(
            ("acronym", anchor)
            for anchor in acronym_anchors
            if not AssistantService._acronym_is_supported(
                anchor, evidence_text, source_text
            )
        )
        unsupported_stack_items = (
            AssistantService._unsupported_stack_items(
                answer, evidence_quotes, cited_chunks
            )
            if _STACK_QUESTION_PATTERN.search(question)
            else []
        )
        unsupported_stack_names, unsupported_stack_framing = (
            AssistantService._classify_unsupported_stack_items(
                unsupported_stack_items, evidence_quotes
            )
        )
        has_unclaimed_employer = (
            "does not claim" in source_text and "employer" in source_text
        )
        unsupported_employment_claim = has_unclaimed_employer and any(
            not AssistantService._contains_phrase_in_quotes(
                match.group("employer"), evidence_quotes
            )
            for match in _EMPLOYMENT_CLAIM_PATTERN.finditer(answer)
        )
        has_unclaimed_credential = (
            "does not claim" in source_text
            and "professional certification" in source_text
        )
        unsupported_credential_claim = (
            has_unclaimed_credential
            and _CREDENTIAL_CLAIM_PATTERN.search(answer)
            and not _CREDENTIAL_NEGATION_PATTERN.search(answer)
        )
        contradicts_explicitly_missing_experience = (
            re.search(r"\bdoes not claim a specific number of years\b", source_text)
            and re.search(r"\byears?\b", answer.casefold())
            and not re.search(
                r"\b(?:does not claim|doesn't claim|no specific number)\b",
                answer.casefold(),
            )
        )
        source_marks_project_incomplete = (
            "project is in development" in source_text
            or "not presented as completed features" in source_text
        )
        unsupported_project_completion_claim = (
            source_marks_project_incomplete
            and bool(_PROJECT_COMPLETION_CLAIM_PATTERN.search(answer))
            and not bool(_PROJECT_COMPLETION_CLAIM_PATTERN.search(evidence_text))
        )
        failed_checks = []
        if coverage < MIN_GROUNDING_TERM_COVERAGE:
            failed_checks.append("low_term_coverage")
        if unsupported_anchors:
            failed_checks.append("unsupported_numeric_or_acronym_claim")
        if unsupported_stack_names:
            failed_checks.append("unsupported_stack_item")
        if unsupported_stack_framing:
            failed_checks.append("unsupported_stack_framing")
        if unsupported_employment_claim:
            failed_checks.append("unsupported_employment_claim")
        if unsupported_credential_claim:
            failed_checks.append("unsupported_credential_claim")
        if contradicts_explicitly_missing_experience:
            failed_checks.append("experience_claim_conflict")
        if unsupported_project_completion_claim:
            failed_checks.append("project_status_conflict")
        rejected_anchor_fingerprints = (
            tuple(
                self._anchor_fingerprint(kind, anchor)
                for kind, anchor in unsupported_anchors
            )
            + tuple(
                self._anchor_fingerprint("stack_item", item)
                for item in unsupported_stack_names
            )
            + tuple(
                self._anchor_fingerprint("stack_framing", item)
                for item in unsupported_stack_framing
            )
        )
        return _GroundingResult(
            failed_checks=tuple(failed_checks),
            term_coverage=coverage,
            unsupported_anchor_count=len(unsupported_anchors),
            unsupported_stack_item_count=len(unsupported_stack_items),
            unsupported_stack_framing_count=len(unsupported_stack_framing),
            rejected_anchor_fingerprints=rejected_anchor_fingerprints,
        )

    def _recover_stack_answer(
        self,
        question: str,
        relevant_chunks: list[RetrievedChunk],
        cited_chunks: list[RetrievedChunk],
        evidence_by_id: dict[str, list[str]],
    ) -> _StackAnswerRecovery:
        if not self._is_explicit_stack_question(question):
            return _StackAnswerRecovery(
                answer=None,
                chunk=None,
                evidence_quote=None,
                rejection_reason="question_not_explicit_stack_request",
            )

        normalized_question = self._normalized_match_text(question)
        project_sources: set[str] = set()
        for chunk in relevant_chunks:
            if not chunk.source.startswith("projects/"):
                continue
            project_slug = (
                chunk.source.removeprefix("projects/")
                .removesuffix(".md")
                .replace("-", " ")
            )
            project_names = {
                self._normalized_match_text(chunk.title),
                self._normalized_match_text(project_slug),
            }
            if any(
                name and f" {name} " in f" {normalized_question} "
                for name in project_names
            ):
                project_sources.add(chunk.source)

        project_candidate_count = len(project_sources)
        if project_candidate_count == 0:
            return _StackAnswerRecovery(
                answer=None,
                chunk=None,
                evidence_quote=None,
                rejection_reason="project_reference_not_explicit",
            )
        if project_candidate_count > 1:
            return _StackAnswerRecovery(
                answer=None,
                chunk=None,
                evidence_quote=None,
                rejection_reason="project_reference_ambiguous",
                project_candidate_count=project_candidate_count,
            )

        cited_project_chunks = [
            chunk for chunk in cited_chunks if chunk.source in project_sources
        ]
        if not cited_project_chunks:
            return _StackAnswerRecovery(
                answer=None,
                chunk=None,
                evidence_quote=None,
                rejection_reason="project_source_not_cited",
                project_candidate_count=project_candidate_count,
            )

        statements: dict[str, tuple[str, RetrievedChunk, str]] = {}
        for chunk in cited_project_chunks:
            for quote in evidence_by_id.get(chunk.id, []):
                for statement in self._technology_stack_statements(quote):
                    key = self._normalized_match_text(statement)
                    statements.setdefault(key, (statement, chunk, quote))

        statement_count = len(statements)
        if statement_count == 0:
            return _StackAnswerRecovery(
                answer=None,
                chunk=None,
                evidence_quote=None,
                rejection_reason="no_explicit_stack_statement",
                project_candidate_count=project_candidate_count,
            )
        if statement_count > 1:
            return _StackAnswerRecovery(
                answer=None,
                chunk=None,
                evidence_quote=None,
                rejection_reason="multiple_stack_statements_ambiguous",
                project_candidate_count=project_candidate_count,
                stack_statement_count=statement_count,
            )

        statement, chunk, quote = next(iter(statements.values()))
        return _StackAnswerRecovery(
            answer=statement,
            chunk=chunk,
            evidence_quote=quote,
            rejection_reason=None,
            project_candidate_count=project_candidate_count,
            stack_statement_count=statement_count,
        )

    @staticmethod
    def _is_explicit_stack_question(question: str) -> bool:
        return bool(
            _EXPLICIT_STACK_QUESTION_PATTERN.search(
                AssistantService._normalized_match_text(question)
            )
        )

    @staticmethod
    def _technology_stack_statements(quote: str) -> list[str]:
        normalized_quote = " ".join(quote.split())
        statements: list[str] = []
        for sentence in re.split(r"(?<=[.!?])\s+", normalized_quote):
            match = _TECH_STACK_STATEMENT_PATTERN.search(sentence)
            if not match:
                continue
            items = next(
                (
                    match.group(name)
                    for name in (
                        "stack_items",
                        "category_items",
                        "built_items",
                        "uses_items",
                    )
                    if match.group(name)
                ),
                "",
            ).strip()
            list_items = re.split(r"\s*(?:[,;]|\band\b|\bor\b)\s*", items)
            has_named_item = any(
                re.match(r"[A-Z][A-Za-z0-9+#./-]*\b", item.strip())
                for item in list_items
            )
            if not has_named_item:
                continue
            if AssistantService._is_verbatim_evidence(sentence, quote):
                statements.append(sentence.strip())
        return statements

    def _anchor_fingerprint(self, kind: str, anchor: str) -> str:
        secret = self.settings.rate_limit_hash_secret.get_secret_value().encode()
        fingerprint = hmac.new(secret, anchor.casefold().encode(), sha256).hexdigest()[
            :12
        ]
        return f"{kind}:{fingerprint}"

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
        for acronym in _ACRONYM_EXPANSIONS:
            pattern = (
                r"(?<![a-z0-9])"
                + r"[\W_]*".join(re.escape(character) for character in acronym)
                + r"s?(?![a-z0-9])"
            )
            normalized = re.sub(pattern, acronym, normalized, flags=re.IGNORECASE)
        normalized = AssistantService._normalized_match_text(normalized)
        tokens = re.findall(r"[a-z0-9]+", normalized)
        terms: set[str] = set()
        index = 0
        expansions = {
            acronym: [re.findall(r"[a-z0-9]+", expansion) for expansion in phrases]
            for acronym, phrases in _ACRONYM_EXPANSIONS.items()
        }
        while index < len(tokens):
            token = tokens[index]
            canonical_acronym = next(
                (
                    acronym
                    for acronym in _ACRONYM_EXPANSIONS
                    if token in {acronym, _ACRONYM_PLURALS.get(acronym, acronym)}
                ),
                None,
            )
            if canonical_acronym:
                terms.add(f"acronym_{canonical_acronym}")
                index += 1
                continue

            matched_expansion = False
            for acronym, phrases in expansions.items():
                for phrase_tokens in phrases:
                    if tokens[index : index + len(phrase_tokens)] == phrase_tokens:
                        terms.add(f"acronym_{acronym}")
                        index += len(phrase_tokens)
                        matched_expansion = True
                        break
                if matched_expansion:
                    break
            if matched_expansion:
                continue

            if token not in _GROUNDING_STOP_WORDS:
                terms.add(_GROUNDING_TRANSLATIONS.get(token, token))
            index += 1
        return terms

    @staticmethod
    def _normalized_match_text(text: str) -> str:
        normalized = (
            unicodedata.normalize("NFKD", text.casefold())
            .encode("ascii", "ignore")
            .decode("ascii")
        )
        return " ".join(re.findall(r"[a-z0-9]+", normalized))

    @staticmethod
    def _acronym_anchors(text: str) -> set[str]:
        anchors: set[str] = set()
        for acronym in _ACRONYM_EXPANSIONS:
            pattern = (
                r"(?<![a-z0-9])"
                + r"[\W_]*".join(re.escape(character) for character in acronym)
                + r"s?(?![a-z0-9])"
            )
            if re.search(pattern, text, re.IGNORECASE):
                anchors.add(acronym)
        for match in re.findall(r"\b[A-Z][A-Z0-9]{1,}\b", text):
            anchor = match.casefold()
            if anchor.endswith("s") and anchor[:-1] in _ACRONYM_EXPANSIONS:
                anchor = anchor[:-1]
            anchors.add(anchor)
        return anchors

    @staticmethod
    def _acronym_is_supported(anchor: str, evidence: str, source: str) -> bool:
        pattern = (
            r"(?<![a-z0-9])"
            + r"[\W_]*".join(re.escape(character) for character in anchor)
            + r"s?(?![a-z0-9])"
        )
        if re.search(pattern, evidence + " " + source, re.IGNORECASE):
            return True

        expansion_phrases = _ACRONYM_EXPANSIONS.get(anchor, ())
        evidence_terms = AssistantService._normalized_match_text(
            evidence + " " + source
        )
        return any(
            f" {AssistantService._normalized_match_text(expansion)} "
            in (f" {evidence_terms} ")
            for expansion in expansion_phrases
        )

    @staticmethod
    def _unsupported_stack_items(
        answer: str,
        evidence_quotes: list[str],
        cited_chunks: list[RetrievedChunk],
    ) -> list[str]:
        answer_sentences = re.split(r"(?<=[.!?])\s+", answer.strip())
        answer_sentences = [
            sentence
            for sentence in answer_sentences
            if not AssistantService._contains_phrase_in_quotes(
                sentence, evidence_quotes
            )
        ]
        if not answer_sentences:
            return []

        list_text = " ".join(answer_sentences)
        heading, separator, remainder = list_text.partition(":")
        if separator and AssistantService._normalized_match_text(heading) in {
            AssistantService._normalized_match_text(chunk.title)
            for chunk in cited_chunks
        }:
            list_text = remainder

        items = re.split(r"\s*(?:[,;]|\band\b)\s*", list_text, flags=re.IGNORECASE)
        normalized_quotes = [
            AssistantService._normalized_match_text(quote) for quote in evidence_quotes
        ]
        unsupported: list[str] = []
        found_item = False
        for item in items:
            normalized_item = AssistantService._normalized_match_text(
                item.strip(" \t\r\n-*•`\"'.,:;")
            )
            if not normalized_item:
                continue
            found_item = True
            if not any(
                f" {normalized_item} " in f" {quote} " for quote in normalized_quotes
            ):
                unsupported.append(item.strip())
        if not found_item:
            return [answer.strip()]
        return unsupported

    @staticmethod
    def _classify_unsupported_stack_items(
        items: list[str], evidence_quotes: list[str]
    ) -> tuple[list[str], list[str]]:
        evidence_terms = AssistantService._grounding_terms(" ".join(evidence_quotes))
        unsupported_names: list[str] = []
        unsupported_framing: list[str] = []
        for item in items:
            if re.search(r"\b\d+(?:[.,]\d+)*\b", item):
                unsupported_names.append(item)
            elif AssistantService._grounding_terms(item) & evidence_terms:
                unsupported_framing.append(item)
            else:
                unsupported_names.append(item)
        return unsupported_names, unsupported_framing

    @staticmethod
    def _contains_phrase_in_quotes(phrase: str, quotes: list[str]) -> bool:
        normalized_phrase = AssistantService._normalized_match_text(phrase)
        return any(
            f" {normalized_phrase} "
            in f" {AssistantService._normalized_match_text(quote)} "
            for quote in quotes
        )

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
