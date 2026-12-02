from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator


class ConversationMessage(BaseModel):
    model_config = ConfigDict(extra="forbid")

    role: Literal["user", "assistant"]
    content: str = Field(min_length=1, max_length=1000)

    @field_validator("content")
    @classmethod
    def require_non_whitespace_content(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Conversation messages cannot be blank.")
        return value.strip()


class AssistantQuestion(BaseModel):
    model_config = ConfigDict(extra="forbid")

    question: str = Field(min_length=1, max_length=1000)
    conversation: list[ConversationMessage] = Field(default_factory=list, max_length=8)

    @field_validator("question")
    @classmethod
    def require_non_whitespace_question(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Please enter a question.")
        return value.strip()


class SourceReference(BaseModel):
    title: str
    path: str


class AssistantAnswer(BaseModel):
    answer: str
    sources: list[SourceReference]
