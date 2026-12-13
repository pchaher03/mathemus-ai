"""Talks to Amazon Bedrock (Converse API). Same two functions as ollama_client.py,
so main.py can use either one.

Credentials come from the Lambda's IAM role automatically. Never put AWS keys in code
or environment variables.
"""

import asyncio
import logging
import re

import boto3
from botocore.config import Config
from botocore.exceptions import BotoCoreError, ClientError

from settings import BEDROCK_MAX_TOKENS, MODEL

logger = logging.getLogger("mathemus.bedrock")

# Timeouts well under CloudFront's 60 s limit: 2 attempts x 25 s read + connect.
_client = boto3.client(
    "bedrock-runtime",
    config=Config(read_timeout=25, connect_timeout=5, retries={"max_attempts": 2, "mode": "standard"}),
)

# Qwen3 "thinks" before answering unless told not to; thinking would eat the 400-token cap.
_NO_THINK = "/no_think"
_THINK_BLOCK_RE = re.compile(r"<think>.*?</think>", re.DOTALL)


class BedrockError(Exception):
    """Any failure talking to Bedrock. main.py turns it into a generic 502."""


async def is_up() -> bool:
    """Always True: /health must never call the model (it would cost money on every page load)."""
    return True


def to_converse(messages: list[dict[str, str]]) -> tuple[list[dict], list[dict]]:
    """Turn the Ollama-style message list into Converse's (system, messages).

    - System messages before the first user/assistant turn become the system prompt.
    - Later system messages (math-check and RAG notes) are put in front of the next user
      message, because Converse only allows a system prompt at the top.
    - Consecutive messages with the same role are merged, and the conversation must start
      with a user turn, as Converse requires.
    """
    system: list[dict] = []
    turns: list[dict] = []
    pending_notes: list[str] = []

    for m in messages:
        role, text = m["role"], m["content"]
        if role == "system":
            if turns:
                pending_notes.append(text)
            else:
                system.append({"text": text})
            continue
        if role == "user" and pending_notes:
            text = "\n\n".join(f"[Tutor note, not from the student: {n}]" for n in pending_notes) + "\n\n" + text
            pending_notes = []
        if not turns and role == "assistant":
            continue  # history trimmed mid-conversation: drop a leading tutor turn
        if turns and turns[-1]["role"] == role:
            turns[-1]["content"].append({"text": text})
        else:
            turns.append({"role": role, "content": [{"text": text}]})

    system.append({"text": _NO_THINK})
    return system, turns


def _reply_text(response: dict) -> str:
    blocks = response["output"]["message"]["content"]
    text = "".join(b["text"] for b in blocks if "text" in b)  # skips reasoning blocks
    return _THINK_BLOCK_RE.sub("", text).strip()


def _converse(messages: list[dict[str, str]]) -> str:
    system, turns = to_converse(messages)
    response = _client.converse(
        modelId=MODEL,
        system=system,
        messages=turns,
        inferenceConfig={"maxTokens": BEDROCK_MAX_TOKENS},
    )
    usage = response.get("usage", {})
    logger.info(
        "bedrock_usage input_tokens=%s output_tokens=%s stop_reason=%s",
        usage.get("inputTokens"),
        usage.get("outputTokens"),
        response.get("stopReason"),
    )
    return _reply_text(response)


async def chat_completion(messages: list[dict[str, str]]) -> str:
    """Send messages to the model and return the reply text. Raises BedrockError on failure."""
    try:
        # boto3 is blocking, so run it in a thread to keep the server responsive.
        return await asyncio.to_thread(_converse, messages)
    except (ClientError, BotoCoreError, KeyError) as e:
        raise BedrockError(str(e)) from e
