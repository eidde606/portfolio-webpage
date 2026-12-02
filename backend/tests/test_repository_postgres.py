import os
from datetime import date
from uuid import uuid4

import pytest
from sqlalchemy import create_engine, delete
from sqlalchemy.orm import Session

from app.features.ai_assistant.infrastructure.repository import (
    SqlAssistantRepository,
)
from app.features.ai_assistant.models import DailyUsage, KnowledgeChunk

TEST_USAGE_DATE = date(2000, 1, 1)


@pytest.mark.skipif(
    not os.environ.get("TEST_DATABASE_URL"),
    reason="Set TEST_DATABASE_URL to run PostgreSQL integration tests.",
)
def test_postgres_vector_search_and_daily_usage_limits() -> None:
    engine = create_engine(os.environ["TEST_DATABASE_URL"])
    chunk_id = uuid4().hex
    orthogonal_chunk_id = uuid4().hex
    client_hash = uuid4().hex
    embedding_model = f"integration-test-{uuid4().hex}"
    embedding = [1.0] + [0.0] * 1535
    orthogonal_embedding = [0.0, 1.0] + [0.0] * 1534

    try:
        with Session(engine) as session:
            session.add_all(
                [
                    KnowledgeChunk(
                        id=chunk_id,
                        source=f"test/{chunk_id}.md",
                        title="Integration test document",
                        path="/projects/integration-test",
                        content="A verified integration test chunk.",
                        embedding_model=embedding_model,
                        embedding=embedding,
                    ),
                    KnowledgeChunk(
                        id=orthogonal_chunk_id,
                        source=f"test/{orthogonal_chunk_id}.md",
                        title="Orthogonal integration test document",
                        path="/projects/orthogonal-integration-test",
                        content="An orthogonal integration test chunk.",
                        embedding_model=embedding_model,
                        embedding=orthogonal_embedding,
                    ),
                ]
            )
            session.commit()

            repository = SqlAssistantRepository(session)
            retrieved = repository.retrieve(
                embedding, limit=2, embedding_model=embedding_model
            )

            assert retrieved[0].id == chunk_id
            assert retrieved[0].similarity == pytest.approx(1.0)
            assert retrieved[1].id == orthogonal_chunk_id
            assert retrieved[1].similarity == pytest.approx(0.0)
            assert (
                repository.retrieve(embedding, limit=2, embedding_model="another-model")
                == []
            )

            assert repository.reserve_request(
                TEST_USAGE_DATE, client_hash, client_limit=1, total_limit=1
            )
            assert not repository.reserve_request(
                TEST_USAGE_DATE, client_hash, client_limit=1, total_limit=1
            )

            repository.record_usage(
                TEST_USAGE_DATE,
                client_hash,
                prompt_tokens=13,
                completion_tokens=5,
            )
            usage = session.get(DailyUsage, (TEST_USAGE_DATE, client_hash))
            assert usage is not None
            assert usage.request_count == 1
            assert usage.prompt_tokens == 13
            assert usage.completion_tokens == 5
    finally:
        with Session(engine) as session:
            session.execute(
                delete(KnowledgeChunk).where(
                    KnowledgeChunk.id.in_([chunk_id, orthogonal_chunk_id])
                )
            )
            session.execute(
                delete(DailyUsage).where(
                    DailyUsage.usage_date == TEST_USAGE_DATE,
                    DailyUsage.client_hash == client_hash,
                )
            )
            session.execute(
                delete(DailyUsage).where(
                    DailyUsage.usage_date == TEST_USAGE_DATE,
                    DailyUsage.client_hash == "global",
                )
            )
            session.commit()
        engine.dispose()
