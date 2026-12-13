"""Canned replies for messages the LLM shouldn't need to handle:
identity questions ("who are you?") and off-topic opening messages.
"""

import re

from schemas import ChatRequest

_IDENTITY_RE = re.compile(
    r"\b(who|what)\s+(are\s+you|is\s+mathemus(\s+ai)?)\b"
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

IDENTITY_REPLY = (
    "I'm Mathemus AI, a Socratic math tutor. Instead of handing out direct answers "
    "or full solutions, I help you work through math problems step by step with "
    "guiding questions and hints. Share a math problem or topic you'd like to explore!"
)

OFF_TOPIC_REPLY = (
    "I'm focused on mathematics—please keep things math-related! "
    "Ask a math question or share a problem you're working on and we can tackle it together."
)


def get_canned_reply(req: ChatRequest) -> str | None:
    """Return a canned reply if the message should skip the LLM, else None."""
    msg = req.message.strip()

    if _IDENTITY_RE.search(msg):
        return IDENTITY_REPLY

    # Only redirect off-topic prompts when starting a fresh turn with no math signals
    if not req.history and not _MATH_SIGNAL_RE.search(msg):
        return OFF_TOPIC_REPLY

    return None