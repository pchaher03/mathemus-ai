"""Central configuration: environment variables, file paths, and constants."""

import os
from pathlib import Path

# --- Paths -----------------------------------------------------------------
APP_DIR = Path(__file__).resolve().parent
MATHEMA_DIR = APP_DIR.parent
PROJECT_ROOT = Path(__file__).resolve().parents[3]

PROMPT_PATH = MATHEMA_DIR / "prompts" / "socratic_tutor.txt"
FEEDBACK_PATH = PROJECT_ROOT / "data" / "feedback_signals.jsonl"

# --- Ollama / model --------------------------------------------------------
OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434/api/chat").rstrip("/")
# MATH_MODEL = "mightykatun/qwen2.5-math:1.5b"
# SOCRATIC_MODEL = os.getenv("SOCRATIC_MODEL", "eurecom-ds/phi-3-mini-4k-socratic:latest")
MODEL = os.getenv("MODEL", "qwen2.5:7b")

OLLAMA_CHAT_TIMEOUT_S = 120
OLLAMA_HEALTH_TIMEOUT_S = 3.0

# --- Cloud (AWS) -----------------------------------------------------------
# All of these are set by Terraform on Lambda. Unset locally, so local dev keeps using
# Ollama and the JSONL file exactly as before.
LLM_PROVIDER = os.getenv("LLM_PROVIDER", "ollama")  # "ollama" or "bedrock"
BEDROCK_MAX_TOKENS = int(os.getenv("BEDROCK_MAX_TOKENS", "400"))
FEEDBACK_TABLE = os.getenv("FEEDBACK_TABLE", "")  # DynamoDB table; empty = write the JSONL file
ORIGIN_SECRET = os.getenv("ORIGIN_SECRET", "")  # header CloudFront adds; empty = don't check

# --- Prompting -------------------------------------------------------------
SYSTEM_PROMPT = PROMPT_PATH.read_text(encoding="utf-8").strip()
RAG_MAX_SNIPPETS = 2

# --- Web -------------------------------------------------------------------
# Comma-separated, exact origins (scheme + host, no trailing slash), e.g.
#   CORS_ORIGINS=https://d1234abcd.cloudfront.net
# Defaults to the Vite dev server so local development works without setting anything.
CORS_ORIGINS = [
    origin.strip().rstrip("/")
    for origin in os.getenv(
        "CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173"
    ).split(",")
    if origin.strip()
]