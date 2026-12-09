import { useCallback, useState } from "react";
import { sendChatMessage, sendFeedback } from "../api/mathemaApi";

/**
 * Owns the conversation: the list of messages, sending new ones,
 * and recording feedback on tutor replies.
 *
 * A message looks like:
 *   { id, role: "user" | "assistant", content,
 *     question?,  // assistant only: the student message it answers
 *     feedback?   // assistant only: { rating: "up" | "down", comment } once sent
 *   }
 */
export function useChat() {
  const [messages, setMessages] = useState([]);
  const [isWaiting, setIsWaiting] = useState(false);
  const [error, setError] = useState(null);

  const send = useCallback(
    async (text) => {
      const question = text.trim();
      if (!question || isWaiting) return;

      // The backend expects only role + content for earlier turns.
      const history = messages.map(({ role, content }) => ({ role, content }));

      setError(null);
      setMessages((prev) => [...prev, newMessage("user", question)]);
      setIsWaiting(true);

      try {
        const { reply } = await sendChatMessage(question, history);
        setMessages((prev) => [...prev, { ...newMessage("assistant", reply), question }]);
      } catch {
        setError("The tutor could not be reached. Check that the backend is running and try again.");
      } finally {
        setIsWaiting(false);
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
    setMessages([]);
    setError(null);
  }, []);

  return { messages, isWaiting, error, send, rate, reset };
}

function newMessage(role, content) {
  // Models sometimes start a reply with blank lines; drop them once here.
  return { id: crypto.randomUUID(), role, content: content.replace(/^\n+/, "") };
}
