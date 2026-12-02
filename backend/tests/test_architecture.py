from pathlib import Path

BACKEND_ROOT = Path(__file__).resolve().parents[1]


def test_application_service_does_not_depend_on_infrastructure() -> None:
    source = (
        BACKEND_ROOT
        / "app"
        / "features"
        / "ai_assistant"
        / "application"
        / "service.py"
    ).read_text(encoding="utf-8")

    assert "infrastructure" not in source
    assert "SqlAssistantRepository" not in source
    assert "OpenAIProvider" not in source


def test_http_router_does_not_access_providers_or_repositories_directly() -> None:
    source = (
        BACKEND_ROOT / "app" / "features" / "ai_assistant" / "router.py"
    ).read_text(encoding="utf-8")

    assert "openai_provider" not in source
    assert "repository" not in source
    assert "Session" not in source
