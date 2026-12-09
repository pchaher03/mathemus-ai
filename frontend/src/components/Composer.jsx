import { useEffect } from "react";
import { ArrowUpIcon } from "./Icons";

const MAX_TEXTAREA_HEIGHT = 200; // px, roughly 8 lines

/**
 * Message input pinned to the bottom of the page.
 * Enter sends, Shift+Enter adds a new line. The box grows with its content.
 * `textareaRef` lets the parent focus the input (e.g. after picking an example).
 */
export default function Composer({ value, onChange, onSubmit, disabled, textareaRef }) {
  const canSend = !disabled && value.trim().length > 0;

  // Resize to fit the text whenever it changes.
  useEffect(() => {
    const textarea = textareaRef.current;
    if (!textarea) return;
    textarea.style.height = "auto";
    textarea.style.height = `${Math.min(textarea.scrollHeight, MAX_TEXTAREA_HEIGHT)}px`;
  }, [value, textareaRef]);

  function handleKeyDown(event) {
    if (event.key === "Enter" && !event.shiftKey) {
      event.preventDefault();
      if (canSend) onSubmit();
    }
  }

  return (
    <form
      onSubmit={(event) => {
        event.preventDefault();
        if (canSend) onSubmit();
      }}
      className="flex items-end gap-2 rounded-2xl border border-line bg-surface p-2 shadow-[0_1px_2px_rgba(28,27,24,0.04)] transition-colors focus-within:border-ink-faint"
    >
      <label htmlFor="composer" className="sr-only">
        Your message
      </label>
      <textarea
        id="composer"
        ref={textareaRef}
        rows={1}
        value={value}
        onChange={(event) => onChange(event.target.value)}
        onKeyDown={handleKeyDown}
        placeholder="Describe the problem or your next step…"
        className="max-h-[200px] flex-1 resize-none bg-transparent px-2 py-2 text-[15px] leading-relaxed text-ink placeholder:text-ink-faint focus:outline-none"
      />
      <button
        type="submit"
        disabled={!canSend}
        aria-label="Send message"
        className="flex h-9 w-9 shrink-0 items-center justify-center rounded-xl bg-accent text-paper transition-opacity disabled:opacity-30"
      >
        <ArrowUpIcon />
      </button>
    </form>
  );
}
