"""Request/response models for the API."""

from typing import Literal

from pydantic import BaseModel


class Message(BaseModel):
    role: Literal["user", "assistant"]
    content: str


class ChatRequest(BaseModel):
    message: str
    history: list[Message] = []


class FeedbackRequest(BaseModel):
    message: str
    reply: str
    rating: Literal["up", "down"]
    comment: str | None = None