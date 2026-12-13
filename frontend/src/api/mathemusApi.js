/**
 * Thin wrappers around the Mathemus AI backend (FastAPI, see src/mathemus/app/main.py).
 * Every function throws an Error with a readable message when the request fails.
 */

const API_BASE = import.meta.env.VITE_API_URL ?? "http://127.0.0.1:8000";

async function request(path, options = {}) {
  const response = await fetch(`${API_BASE}${path}`, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });

  if (!response.ok) {
    throw new Error(`${path} failed with status ${response.status}`);
  }
  return response.json();
}

/** GET /health → { status: "ok", model: string, ollama: "up" | "unreachable" } */
export function fetchHealth() {
  return request("/health");
}

/**
 * POST /chat → { reply: string }
 * @param {string} message  The student's new message.
 * @param {{role: "user" | "assistant", content: string}[]} history  Earlier turns.
 * @param {AbortSignal} [signal]  Lets the caller cancel the request (e.g. on "New session").
 */
export function sendChatMessage(message, history, signal) {
  return request("/chat", {
    method: "POST",
    body: JSON.stringify({ message, history }),
    signal,
  });
}

/**
 * POST /feedback → { status: "recorded", needs_review: boolean }
 * @param {{message: string, reply: string, rating: "up" | "down", comment?: string | null}} feedback
 */
export function sendFeedback({ message, reply, rating, comment = null }) {
  return request("/feedback", {
    method: "POST",
    body: JSON.stringify({ message, reply, rating, comment }),
  });
}
