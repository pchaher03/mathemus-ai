"""Persistence for student feedback signals (JSONL, one record per line)."""

import json
import time
from pathlib import Path

from schemas import FeedbackRequest


def append_feedback(path: Path, req: FeedbackRequest) -> None:
    """Append a feedback record. Ratings are noisy signals, so every record needs review."""
    record = {
        "timestamp": time.time(),
        "rating": req.rating,
        "comment": req.comment,
        "message": req.message,
        "reply": req.reply,
        "needs_review": True,
    }
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")