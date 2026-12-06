from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import httpx

app = FastAPI()

OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL = "mightykatun/qwen2.5-math:1.5b"


class ChatRequest(BaseModel):
    message: str


@app.post('/chat')
async def chat(req: ChatRequest):
    payload = {
        "model": MODEL,
        "messages": [{"role": "user", "content": req.message}],
        "stream": False,
    }

    try:
        async with httpx.AsyncClient(timeout=120) as client:
            r = await client.post(OLLAMA_URL, json=payload)
            r.raise_for_status()
    except httpx.HTTPError as e:
        raise HTTPException(status_code=502, detail=f"Ollama error: {e}")

    return {"reply": r.json()["message"]["content"]}
