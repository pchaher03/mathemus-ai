import { useEffect, useRef } from "react";
import Message from "./Message";
import ThinkingIndicator from "./ThinkingIndicator";

export default function MessageList({ messages, isWaiting, error, onRate }) {
  const endRef = useRef(null);

  // Keep the newest message in view.
  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: "smooth", block: "end" });
  }, [messages.length, isWaiting, error]);

  return (
    <div className="space-y-8 py-8">
      {messages.map((message) => (
        <Message key={message.id} message={message} onRate={onRate} />
      ))}

      {isWaiting && <ThinkingIndicator />}

      {error && (
        <p role="alert" className="rounded-lg border border-danger/20 bg-danger-soft px-4 py-3 text-sm text-danger">
          {error}
        </p>
      )}

      <div ref={endRef} />
    </div>
  );
}
