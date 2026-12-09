import json
import logging
import os
from pathlib import Path
import re
import time
from typing import Literal

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import httpx

from math_verifier import equations_equivalent, expressions_equivalent
from knowledge_retriever import retrieve_relevant_notes

logging.basicConfig(
    level = logging.INFO,
    format = "%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger("mathema.api")

app = FastAPI()

origins = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434/api/chat").rstrip("/")
# MATH_MODEL = "mightykatun/qwen2.5-math:1.5b"
SOCRATIC_MODEL = os.getenv("SOCRATIC_MODEL", "eurecom-ds/phi-3-mini-4k-socratic:latest")
PROMPT_PATH = Path(__file__).resolve().parent.parent / "prompts" / "socratic_tutor.txt"
SYSTEM_PROMPT = PROMPT_PATH.read_text(encoding="utf-8").strip()

FEEDBACK_PATH = Path(__file__).resolve().parents[3] / "data" / "feedback_signals.jsonl"
_NON_VARIABLE_LETTERS = {"a", "A", "I"}  # read as English words, not variables

_IDENTITY_RE = re.compile(
    r"\b(who|what)\s+(are\s+you|is\s+mathema)\b"
    r"|\bwhat\s+(can|do)\s+you\s+(do|offer|help\s+with)\b"
    r"|\bhow\s+do\s+you\s+work\b"
    r"|\byour\s+purpose\b",
    flags=re.IGNORECASE,
)

_MATH_SIGNAL_RE = re.compile(
    r"[0-9=+\-*/^()]|\b(solve|equation|variable|expression|factor|simplify|derivative|integral|"
    r"limit|function|graph|fraction|percent|discount|ratio|algebra|geometry|trig|trigonometry|"
    r"calculus|probability|statistics|number|angle|triangle|circle|slope|linear|quadratic)\b",
    flags=re.IGNORECASE,
)


def _ollama_base_url(chat_url: str) -> str:
    if chat_url.endswith("/api/chat"):
        return chat_url[: -len("/api/chat")]
    return chat_url


def _is_math_token(tok: str) -> bool:
    """True for tokens like 3x, 2.5, +, (x, x/4 -- False for words like 'got' or 'to'."""
    if not tok or not re.fullmatch(r"[0-9A-Za-z.+\-*/^()]+", tok):
        return False
    if re.search(r"[A-Za-z]{2,}", tok):  # multi-letter run => English word
        return False
    return tok not in _NON_VARIABLE_LETTERS


def _extract_equations(text: str) -> list[str]:
    """Find 'lhs = rhs' by walking outward from each '=' while tokens look like math."""
    normalized = re.sub(r"\s*=\s*", " = ", text.replace("$", " "))
    tokens = normalized.split()
    results: list[str] = []
    for i, tok in enumerate(tokens):
        if tok != "=":
            continue
        left: list[str] = []
        j = i - 1
        while j >= 0:
            t = tokens[j].rstrip(".,;:?!")
            if not _is_math_token(t):
                break
            left.append(t)
            j -= 1
        right: list[str] = []
        k = i + 1
        while k < len(tokens):
            raw = tokens[k]
            t = raw.rstrip(".,;:?!")
            if not _is_math_token(t):
                break
            right.append(t)
            k += 1
            if t != raw:  # trailing sentence punctuation ends the equation
                break
        if left and right:
            results.append(f"{' '.join(reversed(left))} = {' '.join(right)}")
    return results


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
    if expr_match and "=" not in req.message:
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


class FeedbackRequest(BaseModel):
    message: str
    reply: str
    rating: Literal["up", "down"]
    comment: str | None = None


def _check_scope_or_identity(req: ChatRequest) -> str | None:
    msg = req.message.strip()

    if _IDENTITY_RE.search(msg):
        return (
            "I'm **Mathema**, a Socratic math tutor. Instead of handing out direct answers "
            "or full solutions, I help you work through math problems step by step with "
            "guiding questions and hints. Share a math problem or topic you'd like to explore!"
        )

    # Only redirect off-topic prompts when starting a fresh turn with no math signals
    if not req.history and not _MATH_SIGNAL_RE.search(msg):
        return (
            "I'm focused on mathematics—please keep things math-related! "
            "Ask a math question or share a problem you're working on and we can tackle it together."
        )

    return None


def _build_rag_note(req: ChatRequest) -> str | None:
    recent_user_msgs = [m.content for m in req.history if m.role == "user"][-1:]
    combined_query = " ".join(recent_user_msgs + [req.message])
    snippets = retrieve_relevant_notes(combined_query, max_snippets=2)
    if not snippets:
        return None
    joined = "\n".join(f"- {s}" for s in snippets)
    return (
        "Reference context from local knowledge notes (use only if helpful; "
        "still ask one short Socratic question and never give the final answer):\n"
        f"{joined}"
    )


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
    canned_reply = _check_scope_or_identity(req)
    if canned_reply:
        logger.info("scope_or_identity_handled history_turns=%d", len(req.history))
        return {"reply": canned_reply}
    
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

    rag_note = _build_rag_note(req)
    if rag_note:
        messages.append({"role": "system", "content": rag_note})
        logger.info("rag_context_attached snippets_included=true")
    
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


@app.post("/feedback")
async def feedback(req: FeedbackRequest):
    record = {
        "timestamp": time.time(),
        "rating": req.rating,
        "comment": req.comment,
        "message": req.message,
        "reply": req.reply,
        "needs_review": True,
    }
    FEEDBACK_PATH.parent.mkdir(parents=True, exist_ok=True)
    with FEEDBACK_PATH.open("a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")

    logger.info("feedback_logged rating=%s needs_review=true", req.rating)
    return {"status": "recorded", "needs_review": True}
