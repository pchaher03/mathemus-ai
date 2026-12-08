import logging
import os
from pathlib import Path
import re
import time
from typing import Literal

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import httpx

from math_verifier import equations_equivalent, expressions_equivalent

logging.basicConfig(
    level = logging.INFO,
    format = "%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger("mathema.api")

app = FastAPI()

OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434/api/chat").rstrip("/")
# MATH_MODEL = "mightykatun/qwen2.5-math:1.5b"
SOCRATIC_MODEL = os.getenv("SOCRATIC_MODEL", "eurecom-ds/phi-3-mini-4k-socratic:latest")
PROMPT_PATH = Path(__file__).resolve().parent / "prompts" / "socratic_tutor.txt"
SYSTEM_PROMPT = PROMPT_PATH.read_text(encoding="utf-8").strip()

_EQUATION_RE = re.compile(r"([A-Za-z0-9_().+\-*/^\s]+=[A-Za-z0-9_().+\-*/^\s]+)")


def _ollama_base_url(chat_url: str) -> str:
    if chat_url.endswith("/api/chat"):
        return chat_url[: -len("/api/chat")]
    return chat_url


def _extract_equations(text: str) -> list[str]:
    return [match.group(1).strip().rstrip(".,;?! ") for match in _EQUATION_RE.finditer(text)]


def _build_math_verification_note(req: "ChatRequest") -> str | None:
    current_eqs = _extract_equations(req.message)
    prior_eqs: list[str] = []
    for item in req.history:
        prior_eqs.extend(_extract_equations(item.content))

    if current_eqs and prior_eqs:
        base_eq = prior_eqs[0]
        for candidate_eq in current_eqs:
            if candidate_eq == base_eq:
                continue
            if equations_equivalent(base_eq, candidate_eq) is False:
                return (
                    f'Math check: "{candidate_eq}" is NOT equivalent to "{base_eq}". '
                    "Do not call this step valid or logical; ask one focused guiding "
                    "question to help the student spot what changed unevenly."
                )

    # Check explicit "got <expr>" / "= <expr>" simplifications against a prior expression
    expr_match = re.search(
        r"(?:got|becomes?|simplif(?:y|ied)\s+to)\s+([A-Za-z0-9_().+\-*/^\s]+)",
        req.message,
        flags=re.IGNORECASE,
    )
    if expr_match:
        candidate_expr = expr_match.group(1).strip().rstrip(".?!")
        for item in reversed(req.history):
            for prior_eq in _extract_equations(item.content):
                if "=" in prior_eq:
                    lhs = prior_eq.split("=", 1)[0].strip()
                    if expressions_equivalent(lhs, candidate_expr) is False:
                        return (
                            f'Math check: "{candidate_expr}" is NOT equivalent to "{lhs}". '
                            "Do not validate it; ask a focused guiding question so the "
                            "student checks the algebraic step."
                        )

    return None


class Message(BaseModel):
    role: Literal["user", "assistant"]
    content: str


class ChatRequest(BaseModel):
    message: str
    history: list[Message] = []


@app.get("/health")
async def health():
    base_url = _ollama_base_url(OLLAMA_URL)
    ollama_status = "up"

    try:
        async with httpx.AsyncClient(timeout = 3.0) as client:
            r = await client.get(f"{base_url}/api/tags")
            r.raise_for_status()
    except httpx.HTTPError:
        ollama_status = "unreachable"
        logger.warning("health_check_ollama_unreachable base_url=%s", base_url)

    return {
        "status": "ok",
        "model": SOCRATIC_MODEL,
        "ollama": ollama_status,
    }


@app.post('/chat')
async def chat(req: ChatRequest):
    start_time = time.perf_counter()
    messages: list[dict[str, str]] = [
        {"role": "system", "content": SYSTEM_PROMPT},
    ]
    for item in req.history:
        messages.append({"role": item.role, "content": item.content})

    verification_note = _build_math_verification_note(req)
    if verification_note:
        messages.append({"role": "system", "content": verification_note})
        logger.info("math_verifier_flag triggered=not_equivalent")
    
    messages.append({"role": "user", "content": req.message})

    payload = {
        "model": SOCRATIC_MODEL,
        "messages": messages,
        "stream": False,
    }

    logger.info(
        "chat_request model=%s history_turns=%d message_chars=%d",
        SOCRATIC_MODEL,
        len(req.history),
        len(req.message),
    )

    try:
        async with httpx.AsyncClient(timeout=120) as client:
            r = await client.post(OLLAMA_URL, json=payload)
            r.raise_for_status()
    except httpx.HTTPError as e:
        elapsed_ms = (time.perf_counter() - start_time) * 1000
        logger.exception("ollama_request_failed model=%s duration_ms=%.1f", SOCRATIC_MODEL, elapsed_ms)
        raise HTTPException(status_code=502, detail=f"Ollama error: {e}")

    reply = r.json()["message"]["content"]
    elapsed_ms = (time.perf_counter() - start_time) * 1000
    logger.info(
        "chat_response model=%s history_turns=%d reply_chars=%d duration_ms=%.1f",
        SOCRATIC_MODEL,
        len(req.history),
        len(reply),
        elapsed_ms,
    )

    return {"reply": reply}
