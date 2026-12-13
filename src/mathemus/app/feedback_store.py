"""Persistence for student feedback signals: a JSONL file locally, DynamoDB on AWS."""

import json
import time
import uuid
from functools import lru_cache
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


@lru_cache(maxsize=1)
def _dynamodb_table(table_name: str):
    import boto3  # only needed on AWS

    return boto3.resource("dynamodb").Table(table_name)


def put_feedback(table_name: str, req: FeedbackRequest) -> None:
    """Write one feedback record to DynamoDB (blocking: call it with asyncio.to_thread)."""
    _dynamodb_table(table_name).put_item(
        Item={
            "id": str(uuid.uuid4()),
            "timestamp": int(time.time()),
            "rating": req.rating,
            "comment": req.comment,
            "message": req.message,
            "reply": req.reply,
            "needs_review": True,
        }
    )
