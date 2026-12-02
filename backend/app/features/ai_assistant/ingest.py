from pathlib import Path

from app.core.config import get_settings
from app.core.database import SessionLocal
from app.features.ai_assistant.chunking import (
    KnowledgeDocument,
    load_markdown_document,
    split_into_chunks,
)
from app.features.ai_assistant.infrastructure.openai_provider import OpenAIProvider
from app.features.ai_assistant.infrastructure.repository import SqlAssistantRepository

KNOWLEDGE_DIRECTORY = Path(__file__).resolve().parents[3] / "knowledge"


def source_page(source: str) -> str:
    if source == "professional-profile.md":
        return "/about"
    if source == "education.md":
        return "/education"
    if source == "technical-expertise.md":
        return "/expertise"
    if source == "engineering-philosophy.md":
        return "/about"

    return f"/projects/{Path(source).stem}"


def load_knowledge_documents(directory: Path) -> list[KnowledgeDocument]:
    documents = []
    for file_path in sorted(directory.rglob("*.md")):
        source = file_path.relative_to(directory).as_posix()
        documents.append(
            load_markdown_document(
                source=source,
                content=file_path.read_text(encoding="utf-8"),
                path=source_page(source),
            )
        )
    return documents


def main() -> None:
    settings = get_settings()
    provider = OpenAIProvider(settings)
    documents = load_knowledge_documents(KNOWLEDGE_DIRECTORY)
    if not documents:
        raise ValueError("No Markdown knowledge documents were found.")

    chunks = [chunk for document in documents for chunk in split_into_chunks(document)]
    embeddings = provider.embed_many([chunk.content for chunk in chunks])
    with SessionLocal() as session:
        repository = SqlAssistantRepository(session)
        repository.replace_all_chunks(
            chunks, embeddings.vectors, settings.embedding_model
        )
    print(
        f"Ingested {len(chunks)} chunks from {len(documents)} documents "
        f"({embeddings.prompt_tokens} embedding tokens)."
    )


if __name__ == "__main__":
    main()
