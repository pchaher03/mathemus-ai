import asyncio

import pytest

from src.mathemus.app.disconnect_guard import ClientDisconnected, run_until_disconnect


class _FakeRequest:
    """Stands in for fastapi.Request: reports a disconnect after `after_checks` polls."""

    def __init__(self, after_checks: int | None):
        self.after_checks = after_checks
        self.checks = 0

    async def is_disconnected(self) -> bool:
        self.checks += 1
        return self.after_checks is not None and self.checks >= self.after_checks


def test_returns_result_when_client_stays() -> None:
    async def work() -> str:
        await asyncio.sleep(0.05)
        return "reply"

    result = asyncio.run(run_until_disconnect(_FakeRequest(None), work(), poll_s=0.01))
    assert result == "reply"


def test_cancels_work_when_client_disconnects() -> None:
    state = {"cancelled": False, "finished": False}

    async def slow_work() -> str:
        try:
            await asyncio.sleep(10)
            state["finished"] = True
            return "too late"
        except asyncio.CancelledError:
            state["cancelled"] = True
            raise

    with pytest.raises(ClientDisconnected):
        asyncio.run(run_until_disconnect(_FakeRequest(2), slow_work(), poll_s=0.01))

    assert state == {"cancelled": True, "finished": False}


def test_passes_through_work_errors() -> None:
    async def failing_work() -> str:
        raise ValueError("ollama broke")

    with pytest.raises(ValueError):
        asyncio.run(run_until_disconnect(_FakeRequest(None), failing_work(), poll_s=0.01))