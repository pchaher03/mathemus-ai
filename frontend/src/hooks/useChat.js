import { useCallback, useRef, useState } from "react";
import { sendChatMessage, sendFeedback } from "../api/mathemusApi";

// Keep in sync with MAX_HISTORY_TURNS in src/mathemus/app/schemas.py.
const MAX_HISTORY_TURNS = 20;

/**
 * Owns the conversation: the list of messages, sending new ones,
 * and recording feedback on tutor replies.
 *
 * A message looks like:
 *   { id, role: "user" | "assistant", content,
 *     question?,  // assistant only: the student message it answers
 *     feedback?   // assistant only: { rating: "up" | "down", comment } once sent
 *   }
 *
 * Starting a new session while a reply is on its way cancels that request,
 * and any reply that still arrives for an old session is ignored.
 */
export function useChat() {
  const [messages, setMessages] = useState([]);
  const [isWaiting, setIsWaiting] = useState(false);
  const [error, setError] = useState(null);

  // Goes up by one on every reset. A reply is only shown if the session it was
  // requested in is still the current one.
  const sessionId = useRef(0);
  // Lets reset() cancel the request that is currently waiting for a reply.
  const pendingRequest = useRef(null);

  const send = useCallback(
    async (text) => {
      const question = text.trim();
      if (!question || isWaiting) return;

      // The backend expects only role + content for earlier turns.
      // Only the most recent turns: the backend refuses longer histories (they cost more on Bedrock).
      const history = messages.slice(-MAX_HISTORY_TURNS).map(({ role, content }) => ({ role, content }));

      const session = sessionId.current;
      const controller = new AbortController();
      pendingRequest.current = controller;

      setError(null);
      setMessages((prev) => [...prev, newMessage("user", question)]);
      setIsWaiting(true);

      try {
        const { reply } = await sendChatMessage(question, history, controller.signal);
        if (session !== sessionId.current) return; // session was reset meanwhile
        setMessages((prev) => [...prev, { ...newMessage("assistant", reply), question }]);
      } catch {
        if (session !== sessionId.current) return; // cancelled by reset, not a real error
        setError("The tutor could not be reached. Check that the backend is running and try again.");
      } finally {
        if (session === sessionId.current) {
          setIsWaiting(false);
          pendingRequest.current = null;
        }
      }
    },
    [messages, isWaiting],
  );

  /** Sends a rating for one tutor reply. Throws if the request fails. */
  const rate = useCallback(async (message, rating, comment = "") => {
    const cleanComment = comment.trim() || null;

    await sendFeedback({
      message: message.question,
      reply: message.content,
      rating,
      comment: cleanComment,
    });

    setMessages((prev) =>
      prev.map((m) => (m.id === message.id ? { ...m, feedback: { rating, comment: cleanComment } } : m)),
    );
  }, []);

  const reset = useCallback(() => {
    sessionId.current += 1;
    pendingRequest.current?.abort();
    pendingRequest.current = null;

    setMessages([]);
    setError(null);
    setIsWaiting(false);
  }, []);

  return { messages, isWaiting, error, send, rate, reset };
}

function newMessage(role, content) {
  // Models sometimes start a reply with blank lines; drop them once here.
  return { id: crypto.randomUUID(), role, content: content.replace(/^\n+/, "") };
}