import re
from dataclasses import dataclass
from hashlib import sha256

MAX_CHUNK_CHARACTERS = 1400


@dataclass(frozen=True)
class KnowledgeDocument:
    source: str
    title: str
    path: str
    content: str


@dataclass(frozen=True)
class KnowledgeChunkData:
    id: str
    source: str
    title: str
    path: str
    content: str


def load_markdown_document(source: str, content: str, path: str) -> KnowledgeDocument:
    lines = content.strip().splitlines()
    title = next(
        (line.removeprefix("#").strip() for line in lines if line.startswith("# ")),
        source.removesuffix(".md").replace("-", " ").title(),
    )
    return KnowledgeDocument(
        source=source,
        title=title,
        path=path,
        content=content.strip(),
    )


def split_into_chunks(document: KnowledgeDocument) -> list[KnowledgeChunkData]:
    paragraphs = re.split(r"\n\s*\n", document.content)
    chunks: list[str] = []
    current = ""

    for paragraph in paragraphs:
        paragraph = paragraph.strip()
        if not paragraph:
            continue

        if len(paragraph) > MAX_CHUNK_CHARACTERS:
            if current:
                chunks.append(current)
                current = ""
            chunks.extend(
                paragraph[index : index + MAX_CHUNK_CHARACTERS]
                for index in range(0, len(paragraph), MAX_CHUNK_CHARACTERS)
            )
            continue

        combined = f"{current}\n\n{paragraph}" if current else paragraph
        if len(combined) > MAX_CHUNK_CHARACTERS and current:
            chunks.append(current)
            current = paragraph
        else:
            current = combined

    if current:
        chunks.append(current)

    return [
        KnowledgeChunkData(
            id=sha256(f"{document.source}:{index}:{content}".encode()).hexdigest(),
            source=document.source,
            title=document.title,
            path=document.path,
            content=content,
        )
        for index, content in enumerate(chunks)
    ]
