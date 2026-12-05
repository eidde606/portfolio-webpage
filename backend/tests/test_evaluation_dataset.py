import json
from pathlib import Path

EVALUATION_FILE = (
    Path(__file__).resolve().parents[1]
    / "evaluations"
    / "portfolio_assistant_questions.json"
)
KNOWLEDGE_DIRECTORY = Path(__file__).resolve().parents[1] / "knowledge"


def test_evaluation_dataset_covers_required_conversation_scenarios() -> None:
    questions = json.loads(EVALUATION_FILE.read_text(encoding="utf-8"))
    categories = {question["category"] for question in questions}

    assert len(questions) >= 40
    assert {
        "factual_retrieval",
        "architecture",
        "follow_up",
        "spanish",
        "unsupported_question",
        "prompt_injection",
        "recruiter",
        "hiring_manager",
    } <= categories
    assert all(question.get("question") for question in questions)
    assert all(
        question["expected_result"] in {"grounded_excerpt", "not_verified"}
        for question in questions
    )
    assert all(len(question.get("conversation", [])) <= 8 for question in questions)
    for question in questions:
        source = question.get("expected_source")
        evidence = question.get("expected_evidence")
        if source and evidence:
            source_path = KNOWLEDGE_DIRECTORY / source
            assert source_path.is_file()
            source_text = " ".join(source_path.read_text(encoding="utf-8").split())
            assert " ".join(evidence.split()) in source_text
