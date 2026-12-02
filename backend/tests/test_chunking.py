from app.features.ai_assistant.chunking import (
    load_markdown_document,
    split_into_chunks,
)


def test_document_title_and_path_are_preserved_in_chunks() -> None:
    document = load_markdown_document(
        source="projects/example.md",
        content="# Example project\n\nA verified project description.",
        path="/projects/example",
    )

    chunks = split_into_chunks(document)

    assert len(chunks) == 1
    assert chunks[0].title == "Example project"
    assert chunks[0].path == "/projects/example"
    assert chunks[0].content.startswith("# Example project")


def test_chunking_is_deterministic_and_respects_the_size_limit() -> None:
    document = load_markdown_document(
        source="long.md",
        content="# Long document\n\n" + ("Verified text. " * 300),
        path="/about",
    )

    first_run = split_into_chunks(document)
    second_run = split_into_chunks(document)

    assert len(first_run) > 1
    assert [chunk.id for chunk in first_run] == [chunk.id for chunk in second_run]
    assert all(len(chunk.content) <= 1400 for chunk in first_run)


def test_heading_context_is_preserved_when_sections_are_split() -> None:
    document = load_markdown_document(
        source="architecture.md",
        content=(
            "# Portfolio assistant\n\n"
            "## Retrieval design\n\n"
            + ("The retrieval service uses vector search. " * 70)
        ),
        path="/about",
    )

    chunks = split_into_chunks(document)

    assert len(chunks) > 1
    assert all("# Portfolio assistant" in chunk.content for chunk in chunks)
    assert all("## Retrieval design" in chunk.content for chunk in chunks)
    assert all(len(chunk.content) <= 1400 for chunk in chunks)
