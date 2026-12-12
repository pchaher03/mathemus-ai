"""FastAPI entrypoint: app setup and HTTP routes only.

Business logic lives in sibling modules:
  settings.py            config, paths, env vars
  schemas.py             request models
  guardrails.py          identity / off-topic canned replies
  tutor_context.py       builds the message list (history, math check, RAG)
  ollama_client.py       talks to Ollama
  feedback_store.py      writes feedback JSONL
  disdconnetc_guard.py   cancels the LLM call when the broser disconnects
"""

import asyncio
import logging
import time

from fastapi import FastAPI, HTTPException, Request, Response
from fastapi.middleware.cors import CORSMiddleware
import httpx

import ollama_client
from disconnect_guard import ClientDisconnected, run_until_disconnect
from feedback_store import append_feedback
from guardrails import get_canned_reply
from schemas import ChatRequest, FeedbackRequest
from settings import CORS_ORIGINS, FEEDBACK_PATH, MODEL
from tutor_context import build_ollama_messages

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger("mathema.api")

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)


@app.get("/health")
async def health():
    ollama_status = "up" if await ollama_client.is_up() else "unreachable"
    return {
        "status": "ok",
        "model": MODEL,
        "ollama": ollama_status,
    }


@app.post("/chat")
async def chat(req: ChatRequest, request: Request):
    canned_reply = get_canned_reply(req)
    if canned_reply:
        logger.info("scope_or_identity_handled history_turns=%d", len(req.history))
        return {"reply": canned_reply}

    start_time = time.perf_counter()
    # The math check is blocking SymPy work; a thread keeps the server answering other students.
    messages = await asyncio.to_thread(build_ollama_messages, req)

    logger.info(
        "chat_request model=%s history_turns=%d message_chars=%d",
        MODEL,
        len(req.history),
        len(req.message),
    )

    try:
        reply = await run_until_disconnect(
            request,
            ollama_client.chat_completion(messages)
        )
    except ClientDisconnected:
        elapsed_ms = (time.perf_counter() - start_time) * 1000
        logger.info(
            "chat_cancelled_by_client model=%s history_turns=%d duration_ms=%.1f",
            MODEL,
            len(req.history),
            elapsed_ms,
        )
        # Nobody is listening any more. 499 is the usual "client closed request"
        # code; the browser never sees it. The partial reply is dropped, never stored.
        return Response(status_code=499)
    except httpx.HTTPError as e:
        elapsed_ms = (time.perf_counter() - start_time) * 1000
        logger.exception(
            "ollama_request_failed model=%s duration_ms=%.1f", MODEL, elapsed_ms
        )
        # Full error is in the log above; the browser only gets a generic message.
        raise HTTPException(
            status_code=502, 
            detail="The tutor is unavailable right now. Please try again."
        )

    elapsed_ms = (time.perf_counter() - start_time) * 1000
    logger.info(
        "chat_response model=%s history_turns=%d reply_chars=%d duration_ms=%.1f",
        MODEL,
        len(req.history),
        len(reply),
        elapsed_ms,
    )
    return {"reply": reply}


@app.post("/feedback")
async def feedback(req: FeedbackRequest):
    # FEEDBACK_PATH is looked up here (not inside feedback_store) so tests can
    # monkeypatch main.FEEDBACK_PATH.
    append_feedback(FEEDBACK_PATH, req)
    logger.info("feedback_logged rating=%s needs_review=true", req.rating)
    return {"status": "recorded", "needs_review": True}