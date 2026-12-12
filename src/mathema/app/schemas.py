"""Request/response models for the API."""

from typing import Literal

from pydantic import BaseModel, Field

# Limits keep LLM cost per request bounded. Keep MAX_HISTORY_TURNS in sync with
# MAX_HISTORY_TURNS in frontend/src/hooks/useChat.js.
MAX_MESSAGE_CHARS = 2000
MAX_TURN_CHARS = 4000
MAX_HISTORY_TURNS = 20
MAX_COMMENT_CHARS = 1000


class Message(BaseModel):
    role: Literal["user", "assistant"]
    content: str = Field(max_length=MAX_TURN_CHARS)


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=MAX_MESSAGE_CHARS)
    history: list[Message] = Field(default_factory=list, max_length=MAX_HISTORY_TURNS)


class FeedbackRequest(BaseModel):
    message: str = Field(max_length=MAX_TURN_CHARS)
    reply: str = Field(max_length=MAX_TURN_CHARS)
    rating: Literal["up", "down"]
    comment: str | None = Field(default=None, max_length=MAX_COMMENT_CHARS)