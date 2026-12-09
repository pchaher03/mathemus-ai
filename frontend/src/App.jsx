import { useRef, useState } from "react";

import Composer from "./components/Composer";
import EmptyState from "./components/EmptyState";
import Header from "./components/Header";
import MessageList from "./components/MessageList";
import { useBackendHealth } from "./hooks/useBackendHealth";
import { useChat } from "./hooks/useChat";

/** Page layout: header on top, conversation in the middle, input pinned to the bottom. */
export default function App() {
  const health = useBackendHealth();
  const chat = useChat();
  const [draft, setDraft] = useState("");
  const composerRef = useRef(null);

  const hasConversation = chat.messages.length > 0;

  function handleSend() {
    chat.send(draft);
    setDraft("");
  }

  function handlePickExample(example) {
    setDraft(example);
    composerRef.current?.focus();
  }

  function handleNewSession() {
    chat.reset();
    setDraft("");
    health.refresh();
  }

  return (
    <div className="flex min-h-dvh flex-col">
      <Header health={health} onNewSession={handleNewSession} canStartNew={hasConversation} />

      <main className="mx-auto w-full max-w-3xl flex-1 px-5">
        {hasConversation ? (
          <MessageList messages={chat.messages} isWaiting={chat.isWaiting} error={chat.error} onRate={chat.rate} />
        ) : (
          <EmptyState onPick={handlePickExample} />
        )}
      </main>

      <footer className="sticky bottom-0 bg-gradient-to-t from-paper from-70% to-transparent pt-6 pb-4">
        <div className="mx-auto max-w-3xl px-5">
          <Composer
            textareaRef={composerRef}
            value={draft} onChange={setDraft} onSubmit={handleSend} disabled={chat.isWaiting} />
          <p className="mt-2 text-center text-xs text-ink-faint">
            Enter to send · Shift + Enter for a new line
          </p>
        </div>
      </footer>
    </div>
  );
}
