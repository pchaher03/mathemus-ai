"""Stop work when the browser gives up on a request.

The frontend aborts its fetch when the student clicks "New session". FastAPI does
not stop the endpoint on its own when that happens, so the LLM call would keep
running for nothing. run_until_disconnect() runs the call as a task, checks every
`poll_s` seconds whether the client is still there, and cancels the task if not.
Cancelling the task closes the HTTP connection to Ollama, and Ollama then stops
generating.
"""

import asyncio
from collections.abc import Awaitable
from typing import TypeVar

from fastapi import Request

T = TypeVar("T")

DISCONNECT_POLL_S = 0.5


class ClientDisconnected(Exception):
    """The client closed the connection before the work finished."""


async def run_until_disconnect(
    request: Request, work: Awaitable[T], poll_s: float = DISCONNECT_POLL_S
) -> T:
    """Await `work`, but cancel it and raise ClientDisconnected if the client leaves."""
    task = asyncio.ensure_future(work)
    try:
        while True:
            done, _ = await asyncio.wait({task}, timeout=poll_s)
            if done:
                return task.result()  # re-raises the task's own error, e.g. httpx.HTTPError
            if await request.is_disconnected():
                raise ClientDisconnected()
    finally:
        # Runs on disconnect, and also if this endpoint itself gets cancelled
        # (e.g. server shutdown), so the Ollama call never outlives the request.
        if not task.done():
            task.cancel()
            try:
                await task
            except BaseException:
                pass