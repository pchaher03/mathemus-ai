import { useIsScrolledUp } from "../hooks/useIsScrolledUp";
import { ArrowDownIcon } from "./Icons";

// Floating button above the composer. Appears when the user has scrolled up
// and smoothly scrolls back to the newest message.
export default function ScrollToLatestButton() {
  const isScrolledUp = useIsScrolledUp();

  function scrollToBottom() {
    window.scrollTo({ top: document.documentElement.scrollHeight, behavior: "smooth" });
  }

  return (
    <button
      type="button"
      onClick={scrollToBottom}
      aria-label="Jump to latest message"
      aria-hidden={!isScrolledUp}
      tabIndex={isScrolledUp ? 0 : -1}
      className={`absolute -top-12 left-1/2 flex -translate-x-1/2 items-center gap-1.5 rounded-full border border-line bg-surface px-3 py-1.5 text-sm text-ink-muted shadow-sm transition-all duration-200 hover:text-ink ${
        isScrolledUp ? "opacity-100" : "pointer-events-none translate-y-2 opacity-0"
      }`}
    >
      <ArrowDownIcon width={14} height={14} />
      Latest
    </button>
  );
}