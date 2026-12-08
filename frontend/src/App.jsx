import { useState } from "react";
import { sendChat, sendFeedback } from "./lib/api";

export default function App() {
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  async function handleSubmit(e) {
    e.preventDefault();
    const trimmed = input.trim();
    if (!trimmed || loading) return;

    setError(null);
    const history = messages.map(({ role, content }) => ({ role, content }));

    const userMsg = {
      id: crypto.randomUUID(),
      role: "user",
      content: trimmed,
    };

    setMessages((prev) => [...prev, userMsg]);
    setInput("");
    setLoading(true);

    try {
      const data = await sendChat(trimmed, history);
      const assistantMsg = {
        id: crypto.randomUUID(),
        role: "assistant",
        content: data.reply,
        promptForReply: trimmed,
        feedbackSent: null,
      };
      setMessages((prev) => [...prev, assistantMsg]);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to reach backend");
    } finally {
      setLoading(false);
    }
  }

  async function handleFeedback(msg, rating) {
    if (!msg.promptForReply) return;
    try {
      await sendFeedback({
        message: msg.promptForReply,
        reply: msg.content,
        rating,
      });
      setMessages((prev) =>
        prev.map((m) => (m.id === msg.id ? { ...m, feedbackSent: rating } : m))
      );
    } catch {
      setError("Could not record feedback");
    }
  }

  function handleReset() {
    setMessages([]);
    setError(null);
  }

  return (
    <main className="mx-auto flex min-h-screen max-w-2xl flex-col p-4">
      <header className="mb-4 flex items-center justify-between border-b pb-3">
        <h1 className="text-xl font-semibold">Mathema Socratic Tutor</h1>
        <button
          type="button"
          onClick={handleReset}
          className="rounded border px-3 py-1 text-sm hover:bg-gray-100"
        >
          New Chat
        </button>
      </header>

      <section className="flex-1 space-y-3 overflow-y-auto pb-4">
        {messages.map((m) => (
          <div
            key={m.id}
            className={`rounded-lg p-3 whitespace-pre-wrap ${
              m.role === "user"
                ? "ml-auto max-w-[85%] bg-blue-600 text-white"
                : "mr-auto max-w-[85%] bg-gray-100 text-gray-900"
            }`}
          >
            <p>{m.content}</p>
            {m.role === "assistant" && (
              <div className="mt-2 flex gap-2 text-xs">
                <button
                  type="button"
                  onClick={() => handleFeedback(m, "up")}
                  className={`rounded border px-2 py-0.5 ${
                    m.feedbackSent === "up" ? "bg-green-200" : "bg-white text-gray-800"
                  }`}
                >
                  Good
                </button>
                <button
                  type="button"
                  onClick={() => handleFeedback(m, "down")}
                  className={`rounded border px-2 py-0.5 ${
                    m.feedbackSent === "down" ? "bg-red-200" : "bg-white text-gray-800"
                  }`}
                >
                  Needs work
                </button>
              </div>
            )}
          </div>
        ))}
        {loading && <p className="text-sm text-gray-500">Tutor is thinking...</p>}
        {error && <p className="text-sm text-red-600">{error}</p>}
      </section>

      <form onSubmit={handleSubmit} className="flex gap-2 border-t pt-3">
        <input
          type="text"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="Ask a math question or share your next step..."
          disabled={loading}
          className="flex-1 rounded border px-3 py-2"
        />
        <button
          type="submit"
          disabled={loading || !input.trim()}
          className="rounded bg-blue-600 px-4 py-2 text-white disabled:opacity-50"
        >
          Send
        </button>
      </form>
    </main>
  );
}