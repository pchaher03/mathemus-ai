from pathlib import Path
from typing import Literal

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import httpx

app = FastAPI()

OLLAMA_URL = "http://localhost:11434/api/chat"

# MATH_MODEL = "mightykatun/qwen2.5-math:1.5b"
SOCRATIC_MODEL = "eurecom-ds/phi-3-mini-4k-socratic:latest"

PROMPT_PATH = Path(__file__).resolve().parent / "prompts" / "socratic_tutor.txt"
SYSTEM_PROMPT = PROMPT_PATH.read_text(encoding="utf-8").strip()


class Message(BaseModel):
    role: Literal["user", "assistant"]
    content: str


class ChatRequest(BaseModel):
    message: str
    history: list[Message] = []


@app.post('/chat')
async def chat(req: ChatRequest):
    messages: list[dict[str, str]] = [
        {"role": "system", "content": SYSTEM_PROMPT},
    ]

    for item in req.history:
        messages.append({"role": item.role, "content": item.content})

    messages.append({"role": "user", "content": req.message})

    payload = {
        "model": SOCRATIC_MODEL,
        "messages": messages,
        "stream": False,
    }

    try:
        async with httpx.AsyncClient(timeout=120) as client:
            r = await client.post(OLLAMA_URL, json=payload)
            r.raise_for_status()
    except httpx.HTTPError as e:
        raise HTTPException(status_code=502, detail=f"Ollama error: {e}")

    return {"reply": r.json()["message"]["content"]}
