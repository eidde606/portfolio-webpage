from datetime import date

from sqlalchemy import delete, select, update
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from app.features.ai_assistant.application.contracts import RetrievedChunk
from app.features.ai_assistant.chunking import KnowledgeChunkData
from app.features.ai_assistant.models import DailyUsage, KnowledgeChunk

GLOBAL_CLIENT_HASH = "global"


class SqlAssistantRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def reserve_request(
        self,
        usage_date: date,
        client_hash: str,
        client_limit: int,
        total_limit: int,
    ) -> bool:
        if not self._increment_request_count(usage_date, client_hash, client_limit):
            self.session.rollback()
            return False

        if not self._increment_request_count(
            usage_date, GLOBAL_CLIENT_HASH, total_limit
        ):
            self.session.rollback()
            return False

        self.session.commit()
        return True

    def _increment_request_count(
        self, usage_date: date, client_hash: str, limit: int
    ) -> bool:
        statement = (
            insert(DailyUsage)
            .values(
                usage_date=usage_date,
                client_hash=client_hash,
                request_count=1,
                prompt_tokens=0,
                completion_tokens=0,
            )
            .on_conflict_do_update(
                index_elements=[DailyUsage.usage_date, DailyUsage.client_hash],
                set_={"request_count": DailyUsage.request_count + 1},
                where=DailyUsage.request_count < limit,
            )
            .returning(DailyUsage.request_count)
        )
        return self.session.execute(statement).scalar_one_or_none() is not None

    def retrieve(
        self, embedding: list[float], limit: int, embedding_model: str
    ) -> list[RetrievedChunk]:
        distance = KnowledgeChunk.embedding.cosine_distance(embedding)
        statement = (
            select(KnowledgeChunk, distance.label("distance"))
            .where(KnowledgeChunk.embedding_model == embedding_model)
            .order_by(distance)
            .limit(limit)
        )
        rows = self.session.execute(statement).all()

        return [
            RetrievedChunk(
                id=chunk.id,
                source=chunk.source,
                title=chunk.title,
                path=chunk.path,
                content=chunk.content,
                similarity=1 - float(distance_value),
            )
            for chunk, distance_value in rows
        ]

    def record_usage(
        self,
        usage_date: date,
        client_hash: str,
        prompt_tokens: int,
        completion_tokens: int,
    ) -> None:
        for key in (client_hash, GLOBAL_CLIENT_HASH):
            statement = (
                update(DailyUsage)
                .where(
                    DailyUsage.usage_date == usage_date,
                    DailyUsage.client_hash == key,
                )
                .values(
                    prompt_tokens=DailyUsage.prompt_tokens + prompt_tokens,
                    completion_tokens=(
                        DailyUsage.completion_tokens + completion_tokens
                    ),
                )
            )
            self.session.execute(statement)

        self.session.commit()

    def replace_all_chunks(
        self,
        chunks: list[KnowledgeChunkData],
        embeddings: list[list[float]],
        embedding_model: str,
    ) -> None:
        if len(chunks) != len(embeddings):
            raise ValueError("Each knowledge chunk must have one embedding.")
        if not chunks:
            raise ValueError("At least one knowledge chunk is required.")

        with self.session.begin():
            self.session.execute(delete(KnowledgeChunk))
            self.session.add_all(
                [
                    KnowledgeChunk(
                        id=chunk.id,
                        source=chunk.source,
                        title=chunk.title,
                        path=chunk.path,
                        content=chunk.content,
                        embedding_model=embedding_model,
                        embedding=embedding,
                    )
                    for chunk, embedding in zip(chunks, embeddings, strict=True)
                ]
            )
