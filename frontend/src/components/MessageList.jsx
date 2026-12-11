import { useStickToBottom } from "../hooks/useStickToBottom";
import Message from "./Message";
import ThinkingIndicator from "./ThinkingIndicator";

export default function MessageList({ messages, isWaiting, error, onRate }) {
  // Follow new messages while the user is at the bottom (see the hook for details).
  const sentCount = messages.filter((message) => message.role === "user").length;
  useStickToBottom(sentCount);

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
    </div>
  );
}