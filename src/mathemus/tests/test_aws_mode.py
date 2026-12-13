"""Tests for the AWS-only code paths (Bedrock message conversion, origin secret, DynamoDB feedback).
None of them call AWS."""

import os

import pytest
from fastapi.testclient import TestClient

os.environ.setdefault("AWS_DEFAULT_REGION", "us-east-1")  # boto3 needs a region to build a client

import src.mathemus.app.main as main  # noqa: E402
from bedrock_client import _reply_text, to_converse  # noqa: E402

client = TestClient(main.app)


def test_to_converse_moves_notes_into_next_user_turn() -> None:
    messages = [
        {"role": "system", "content": "You are a tutor."},
        {"role": "user", "content": "Solve 2x + 5 = 17"},
        {"role": "assistant", "content": "Where do you start?"},
        {"role": "system", "content": "Step is NOT equivalent."},
        {"role": "user", "content": "x + 2.5 = 17"},
    ]
    system, turns = to_converse(messages)

    assert system[0] == {"text": "You are a tutor."}
    assert system[-1] == {"text": "/no_think"}
    assert [t["role"] for t in turns] == ["user", "assistant", "user"]
    last = turns[-1]["content"][0]["text"]
    assert "NOT equivalent" in last
    assert last.endswith("x + 2.5 = 17")


def test_to_converse_starts_with_user_and_merges_same_role() -> None:
    messages = [
        {"role": "system", "content": "sys"},
        {"role": "assistant", "content": "leftover tutor turn"},
        {"role": "user", "content": "a"},
        {"role": "user", "content": "b"},
    ]
    _, turns = to_converse(messages)
    assert turns == [{"role": "user", "content": [{"text": "a"}, {"text": "b"}]}]


def test_reply_text_drops_reasoning_and_think_tags() -> None:
    response = {
        "output": {
            "message": {
                "content": [
                    {"reasoningContent": {"reasoningText": {"text": "hmm"}}},
                    {"text": "<think>hidden</think>What undoes +5?"},
                ]
            }
        }
    }
    assert _reply_text(response) == "What undoes +5?"


def test_requests_without_origin_secret_are_refused(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(main, "ORIGIN_SECRET", "s3cret")
    res = client.post("/chat", json={"message": "Solve 2x = 6"})
    assert res.status_code == 403


def test_health_does_not_need_origin_secret(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(main, "ORIGIN_SECRET", "s3cret")

    async def fake_is_up() -> bool:
        return True

    monkeypatch.setattr(main.llm, "is_up", fake_is_up)
    assert client.get("/health").status_code == 200


def test_feedback_goes_to_dynamodb_when_table_is_set(monkeypatch: pytest.MonkeyPatch) -> None:
    saved: dict = {}

    def fake_put(table_name, req) -> None:
        saved["table"] = table_name
        saved["rating"] = req.rating

    monkeypatch.setattr(main, "FEEDBACK_TABLE", "mathemus-ai-feedback")
    monkeypatch.setattr(main, "put_feedback", fake_put)

    res = client.post("/feedback", json={"message": "m", "reply": "r", "rating": "up"})
    assert res.status_code == 200
    assert saved == {"table": "mathemus-ai-feedback", "rating": "up"}


def test_bedrock_error_becomes_generic_502(monkeypatch: pytest.MonkeyPatch) -> None:
    import bedrock_client

    async def failing_chat(messages) -> str:
        raise bedrock_client.BedrockError("AccessDeniedException: secret internal detail")

    # Pretend we're on AWS: use the Bedrock error type and a failing model call.
    monkeypatch.setattr(main, "LLM_ERRORS", (bedrock_client.BedrockError,))
    monkeypatch.setattr(main.llm, "chat_completion", failing_chat)

    res = client.post("/chat", json={"message": "Solve 2x = 6"})
    assert res.status_code == 502
    assert "secret internal detail" not in res.text
    assert res.json() == {"detail": "The tutor is unavailable right now. Please try again."}


def test_feedback_dynamodb_failure_is_generic_502(monkeypatch: pytest.MonkeyPatch) -> None:
    def failing_put(table_name, req) -> None:
        raise RuntimeError("ResourceNotFoundException: internal detail")

    monkeypatch.setattr(main, "FEEDBACK_TABLE", "mathemus-ai-feedback")
    monkeypatch.setattr(main, "put_feedback", failing_put)

    res = client.post("/feedback", json={"message": "m", "reply": "r", "rating": "down"})
    assert res.status_code == 502
    assert "internal detail" not in res.text


def test_bedrock_client_uses_the_model_setting() -> None:
    import bedrock_client

    assert bedrock_client.MODEL == main.MODEL
