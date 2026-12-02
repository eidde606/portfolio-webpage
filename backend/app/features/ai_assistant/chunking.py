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
    headings: dict[int, str] = {}
    section_paragraphs: list[str] = []

    def flush_section() -> None:
        if not section_paragraphs:
            return

        prefix = "\n\n".join(headings.values())
        available = MAX_CHUNK_CHARACTERS - len(prefix) - (2 if prefix else 0)
        current = ""

        def flush_chunk() -> None:
            nonlocal current
            if current:
                chunks.append(f"{prefix}\n\n{current}" if prefix else current)
                current = ""

        for paragraph in section_paragraphs:
            sentences = re.split(r"(?<=[.!?])\s+", paragraph)
            for sentence in sentences:
                while len(sentence) > available:
                    split_at = sentence.rfind(" ", 0, available + 1)
                    if split_at <= 0:
                        split_at = available
                    piece, sentence = (
                        sentence[:split_at].strip(),
                        sentence[split_at:].strip(),
                    )
                    if current:
                        flush_chunk()
                    current = piece
                    flush_chunk()

                combined = f"{current}\n\n{sentence}" if current else sentence
                if len(combined) > available and current:
                    flush_chunk()
                    current = sentence
                else:
                    current = combined

        flush_chunk()
        section_paragraphs.clear()

    for paragraph in paragraphs:
        paragraph = paragraph.strip()
        if not paragraph:
            continue

        heading = re.match(r"^(#{1,6})\s+(.+)$", paragraph)
        if heading:
            flush_section()
            level = len(heading.group(1))
            headings = {
                current_level: text
                for current_level, text in headings.items()
                if current_level < level
            }
            headings[level] = paragraph
            continue

        section_paragraphs.append(paragraph)

    flush_section()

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
