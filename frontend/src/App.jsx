import { useRef, useState } from "react";

import Composer from "./components/Composer";
import EmptyState from "./components/EmptyState";
import Header from "./components/Header";
import MessageList from "./components/MessageList";
import ScrollToLatestButton from "./components/ScrollToLatestButton";
import PrivacyNotice from "./components/PrivacyNotice";
import { useBackendHealth } from "./hooks/useBackendHealth";
import { useChat } from "./hooks/useChat";
import { useHashRoute } from "./hooks/useHashRoute";
import { usePrivacyConsent } from "./hooks/usePrivacyConsent";
import { useTheme } from "./hooks/useTheme";
import AboutPage from "./pages/AboutPage";

/**
 * Page layout: header on top, then either the About page or the chat
 * (conversation in the middle, input pinned to the bottom).
 * Chat state lives here, so visiting About does not lose the conversation.
 */
export default function App() {
  const route = useHashRoute();
  const health = useBackendHealth();
  const chat = useChat();
  const { theme, toggle: toggleTheme } = useTheme();
  const privacy = usePrivacyConsent();
  const [draft, setDraft] = useState("");
  const composerRef = useRef(null);

  const hasConversation = chat.messages.length > 0;

  function handleSend() {
    if (!privacy.accepted) return;
    chat.send(draft);
    setDraft("");
  }

  function handlePickExample(example) {
    setDraft(example);
    composerRef.current?.focus();
  }

  function handleNewSession() {
    window.location.hash = "#/"; // return to the chat if on About
    chat.reset();
    setDraft("");
    health.refresh();
  }

  return (
    <div className="flex min-h-dvh flex-col">
      <Header
        route={route}
        health={health}
        theme={theme}
        onToggleTheme={toggleTheme}
        onNewSession={handleNewSession}
        canStartNew={hasConversation || route === "about"}
      />

      {route === "about" ? (
        <main className="mx-auto w-full max-w-3xl flex-1 px-5">
          <AboutPage />
        </main>
      ) : (
        <>
          <main className="mx-auto w-full max-w-3xl flex-1 px-5">
            {hasConversation ? (
              <MessageList messages={chat.messages} isWaiting={chat.isWaiting} error={chat.error} onRate={chat.rate} />
            ) : (
              <EmptyState onPick={handlePickExample} />
            )}
          </main>

          <footer className="sticky bottom-0 bg-gradient-to-t from-paper from-70% to-transparent pt-6 pb-4">
            <div className="relative mx-auto max-w-3xl px-5">
              {hasConversation && <ScrollToLatestButton />}
              <Composer
                textareaRef={composerRef}
                value={draft}
                onChange={setDraft}
                onSubmit={handleSend}
                disabled={chat.isWaiting || !privacy.accepted}
              />
              <p className="mt-2 text-center text-xs text-ink-faint">
                Enter to send · Shift + Enter for a new line
              </p>
            </div>
          </footer>

          {!privacy.accepted && <PrivacyNotice onAccept={privacy.accept} />}
        </>
      )}
    </div>
  );
}