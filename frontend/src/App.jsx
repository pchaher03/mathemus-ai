import { useEffect, useRef, useState } from "react";
import { checkHealth, sendChat, sendFeedback } from "./lib/api";
import MathText from "./components/MathText";

export default function App() {
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const [health, setHealth] = useState({ status: "checking", ollama: "checking" });
  const [feedbackStatus, setFeedbackStatus] = useState(null);
  const [activeNoteId, setActiveNoteId] = useState(null);
  const [noteText, setNoteText] = useState("");

  const bottomRef = useRef(null);

  async function refreshHealth() {
    try {
      const data = await checkHealth();
      setHealth(data);
    } catch {
      setHealth({ status: "offline", ollama: "unreachable" });
    }
  }

  useEffect(() => {
    refreshHealth();
  }, []);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, loading, activeNoteId]);

  async function submitMessage() {
    const trimmed = input.trim();
    if (!trimmed || loading) return;

    setError(null);
    setFeedbackStatus(null);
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
        feedbackComment: null,
      };
      setMessages((prev) => [...prev, assistantMsg]);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to reach backend");
    } finally {
      setLoading(false);
    }
  }

  function handleSubmit(e) {
    e.preventDefault();
    submitMessage();
  }

  function handleKeyDown(e) {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      submitMessage();
    }
  }

  async function submitFeedback(msg, rating, comment = null) {
    if (!msg.promptForReply) return;
    setFeedbackStatus(null);
    try {
      await sendFeedback({
        message: msg.promptForReply,
        reply: msg.content,
        rating,
        comment: comment && comment.trim() ? comment.trim() : null,
      });
      setMessages((prev) =>
        prev.map((m) =>
          m.id === msg.id
            ? { ...m, feedbackSent: rating, feedbackComment: comment?.trim() || null }
            : m
        )
      );
      setActiveNoteId(null);
      setNoteText("");
      setFeedbackStatus(
        rating === "up" ? "Feedback saved (Good)." : "Feedback saved (Needs work)."
      );
    } catch {
      setFeedbackStatus("Could not record feedback.");
    }
  }

  function handleNeedsWorkClick(msg) {
    if (activeNoteId === msg.id) {
      setActiveNoteId(null);
      setNoteText("");
      return;
    }
    setActiveNoteId(msg.id);
    setNoteText(msg.feedbackComment ?? "");
  }

  function handleReset() {
    setMessages([]);
    setError(null);
    setFeedbackStatus(null);
    setActiveNoteId(null);
    setNoteText("");
    refreshHealth();
  }

  const backendReady = health.status === "ok" && health.ollama === "up";

  return (
    <main className="mx-auto flex min-h-screen max-w-2xl flex-col p-4">
      <header className="mb-4 flex items-center justify-between gap-3 border-b pb-3">
        <div>
          <h1 className="text-xl font-semibold">Mathema Socratic Tutor</h1>
          <button
            type="button"
            onClick={refreshHealth}
            title="Click to re-check backend health"
            className="mt-1 inline-flex items-center gap-1.5 text-xs text-gray-600 hover:text-gray-900"
          >
            <span
              className={`inline-block h-2 w-2 rounded-full ${
                backendReady
                  ? "bg-green-500"
                  : health.status === "checking"
                    ? "bg-yellow-400"
                    : "bg-red-500"
              }`}
            />
            <span>
              API: {health.status} · Ollama: {health.ollama}
            </span>
          </button>
        </div>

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
            <div>
              <MathText text={m.content.replace(/^\n+/, "")} />
            </div>

            {m.role === "assistant" && (
              <div className="mt-2 space-y-2 text-xs">
                <div className="flex items-center gap-2">
                  <button
                    type="button"
                    onClick={() => submitFeedback(m, "up")}
                    className={`rounded border px-2 py-0.5 ${
                      m.feedbackSent === "up"
                        ? "border-green-400 bg-green-200 text-gray-900"
                        : "bg-white text-gray-800 hover:bg-gray-50"
                    }`}
                  >
                    Good
                  </button>
                  <button
                    type="button"
                    onClick={() => handleNeedsWorkClick(m)}
                    className={`rounded border px-2 py-0.5 ${
                      m.feedbackSent === "down"
                        ? "border-red-400 bg-red-200 text-gray-900"
                        : "bg-white text-gray-800 hover:bg-gray-50"
                    }`}
                  >
                    Needs work
                  </button>
                </div>

                {activeNoteId === m.id && (
                  <div className="flex flex-col gap-1.5 rounded border bg-white p-2">
                    <input
                      type="text"
                      value={noteText}
                      onChange={(e) => setNoteText(e.target.value)}
                      onKeyDown={(e) => {
                        if (e.key === "Enter") {
                          e.preventDefault();
                          submitFeedback(m, "down", noteText);
                        }
                      }}
                      placeholder="Optional note for review log (e.g., gave away the answer)..."
                      className="w-full rounded border px-2 py-1 text-xs text-gray-900"
                    />
                    <div className="flex justify-end gap-1.5">
                      <button
                        type="button"
                        onClick={() => {
                          setActiveNoteId(null);
                          setNoteText("");
                        }}
                        className="rounded border px-2 py-0.5 text-gray-600 hover:bg-gray-100"
                      >
                        Cancel
                      </button>
                      <button
                        type="button"
                        onClick={() => submitFeedback(m, "down", noteText)}
                        className="rounded bg-red-600 px-2 py-0.5 text-white hover:bg-red-700"
                      >
                        Save feedback
                      </button>
                    </div>
                  </div>
                )}
              </div>
            )}
          </div>
        ))}

        {loading && <p className="text-sm text-gray-500">Tutor is thinking...</p>}
        {error && <p className="text-sm text-red-600">{error}</p>}
        {feedbackStatus && <p className="text-xs text-gray-600">{feedbackStatus}</p>}
        <div ref={bottomRef} />
      </section>

      <form onSubmit={handleSubmit} className="flex items-end gap-2 border-t pt-3">
        <textarea
          rows={2}
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={handleKeyDown}
          placeholder="Ask a math question or share your next step... (Shift+Enter for new line)"
          disabled={loading}
          className="flex-1 resize-y rounded border px-3 py-2"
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