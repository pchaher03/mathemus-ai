"""FastAPI entrypoint: app setup and HTTP routes only.

Business logic lives in sibling modules:
  settings.py            config, paths, env vars
  schemas.py             request models
  guardrails.py          identity / off-topic canned replies
  tutor_context.py       builds the message list (history, math check, RAG)
  ollama_client.py       talks to Ollama (local development)
  bedrock_client.py      talks to Amazon Bedrock (on AWS)
  feedback_store.py      writes feedback (JSONL file locally, DynamoDB on AWS)
  disconnect_guard.py    cancels the LLM call when the browser disconnects
"""

import asyncio
import hmac
import logging
import time

from fastapi import FastAPI, HTTPException, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import httpx

from disconnect_guard import ClientDisconnected, run_until_disconnect
from feedback_store import append_feedback, put_feedback
from guardrails import get_canned_reply
from schemas import ChatRequest, FeedbackRequest
from settings import (
    CORS_ORIGINS,
    FEEDBACK_PATH,
    FEEDBACK_TABLE,
    LLM_PROVIDER,
    ORIGIN_SECRET,
    MODEL,
)
from tutor_context import build_ollama_messages

# Ollama locally, Bedrock on AWS. Both modules have is_up() and chat_completion().
if LLM_PROVIDER == "bedrock":
    import bedrock_client as llm

    LLM_ERRORS: tuple[type[Exception], ...] = (llm.BedrockError,)
else:
    import ollama_client as llm

    LLM_ERRORS = (httpx.HTTPError,)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger("mathemus.api")

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)


@app.middleware("http")
async def require_cloudfront(request: Request, call_next):
    """On AWS, only accept requests that came through CloudFront (and so through the WAF)."""
    if ORIGIN_SECRET and request.url.path != "/health":
        sent = request.headers.get("x-origin-verify", "")
        if not hmac.compare_digest(sent, ORIGIN_SECRET):
            return JSONResponse({"detail": "Forbidden"}, status_code=403)
    return await call_next(request)


@app.get("/health")
async def health():
    ollama_status = "up" if await llm.is_up() else "unreachable"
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
            llm.chat_completion(messages)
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
    except LLM_ERRORS:
        elapsed_ms = (time.perf_counter() - start_time) * 1000
        logger.exception(
            "llm_request_failed provider=%s model=%s duration_ms=%.1f",
            LLM_PROVIDER,
            MODEL,
            elapsed_ms,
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
    if FEEDBACK_TABLE:
        # On AWS: DynamoDB. boto3 is blocking, so it runs in a thread.
        try:
            await asyncio.to_thread(put_feedback, FEEDBACK_TABLE, req)
        except Exception:
            logger.exception("feedback_save_failed table=%s", FEEDBACK_TABLE)
            raise HTTPException(
                status_code=502,
                detail="Could not save feedback right now. Please try again.",
            )
    else:
        append_feedback(FEEDBACK_PATH, req)
    logger.info("feedback_logged rating=%s needs_review=true", req.rating)
    return {"status": "recorded", "needs_review": True}