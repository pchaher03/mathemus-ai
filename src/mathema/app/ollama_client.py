"""Thin wrapper around the Ollama HTTP API."""

import logging

import httpx

from settings import (
    OLLAMA_CHAT_TIMEOUT_S,
    OLLAMA_HEALTH_TIMEOUT_S,
    OLLAMA_URL,
    SOCRATIC_MODEL,
)

logger = logging.getLogger("mathema.ollama")


def base_url(chat_url: str = OLLAMA_URL) -> str:
    """'http://host:11434/api/chat' -> 'http://host:11434'."""
    suffix = "/api/chat"
    if chat_url.endswith(suffix):
        return chat_url[: -len(suffix)]
    return chat_url


async def is_up() -> bool:
    """True if Ollama answers /api/tags within the health timeout."""
    url = base_url()
    try:
        async with httpx.AsyncClient(timeout=OLLAMA_HEALTH_TIMEOUT_S) as client:
            r = await client.get(f"{url}/api/tags")
            r.raise_for_status()
    except httpx.HTTPError:
        logger.warning("health_check_ollama_unreachable base_url=%s", url)
        return False
    return True


async def chat_completion(messages: list[dict[str, str]]) -> str:
    """Send messages to the Socratic model and return the reply text.

    Raises httpx.HTTPError on connection/HTTP failures; callers decide how to surface it.
    """
    payload = {
        "model": SOCRATIC_MODEL,
        "messages": messages,
        "stream": False,
    }
    async with httpx.AsyncClient(timeout=OLLAMA_CHAT_TIMEOUT_S) as client:
        r = await client.post(OLLAMA_URL, json=payload)
        r.raise_for_status()
    return r.json()["message"]["content"]