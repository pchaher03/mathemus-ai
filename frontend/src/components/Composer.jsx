import { useEffect, useLayoutEffect, useRef, useState } from "react";

import { insertMath } from "../lib/insertMath";
import { ArrowUpIcon, KeyboardIcon } from "./Icons";
import MathKeyboard from "./MathKeyboard";
import MessagePreview from "./MessagePreview";

const MAX_TEXTAREA_HEIGHT = 200; // px, roughly 8 lines

// Any of $ … $, \( … \) or \[ … \] means the draft has math worth previewing.
const MATH_DELIMITER_RE = /\$|\\\(|\\\[/;

/**
 * Message input pinned to the bottom of the page.
 * Enter sends, Shift+Enter adds a new line. The box grows with its content.
 * The keyboard button opens an optional math keyboard; while it is open, or
 * whenever the draft contains math, a preview shows how the message will look.
 * `textareaRef` lets the parent focus the input (e.g. after picking an example).
 */
export default function Composer({ value, onChange, onSubmit, disabled, textareaRef }) {
  const [isKeyboardOpen, setIsKeyboardOpen] = useState(false);
  const pendingCursor = useRef(null); // where to put the cursor after a math insert
  const canSend = !disabled && value.trim().length > 0;
  const showPreview = value.trim().length > 0 && (isKeyboardOpen || MATH_DELIMITER_RE.test(value));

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

  // Called by the math keyboard: insert the snippet; the effect below then
  // puts the cursor inside it.
  function handleInsert(snippet) {
    const textarea = textareaRef.current;
    const { text, cursor } = insertMath(value, textarea.selectionStart, textarea.selectionEnd, snippet);
    pendingCursor.current = cursor;
    onChange(text);
  }

  // Runs right after React writes the new text, before the next keystroke.
  useLayoutEffect(() => {
    const textarea = textareaRef.current;
    if (pendingCursor.current === null || !textarea) return;
    textarea.focus();
    textarea.setSelectionRange(pendingCursor.current, pendingCursor.current);
    pendingCursor.current = null;
  }, [value, textareaRef]);

  return (
    <div className="space-y-2">
      {showPreview && <MessagePreview text={value} />}
      {isKeyboardOpen && <MathKeyboard onInsert={handleInsert} />}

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
          maxLength={2000}
          onChange={(event) => onChange(event.target.value)}
          onKeyDown={handleKeyDown}
          placeholder="Describe the problem or your next step…"
          className="max-h-[200px] flex-1 resize-none bg-transparent px-2 py-2 text-[15px] leading-relaxed text-ink placeholder:text-ink-faint focus:outline-none"
        />
        <button
          type="button"
          onClick={() => setIsKeyboardOpen((open) => !open)}
          aria-label={isKeyboardOpen ? "Hide math keyboard" : "Show math keyboard"}
          aria-pressed={isKeyboardOpen}
          title="Math keyboard"
          className={`flex h-9 w-9 shrink-0 items-center justify-center rounded-xl transition-colors ${
            isKeyboardOpen ? "bg-accent-soft text-ink" : "text-ink-muted hover:bg-line/50 hover:text-ink"
          }`}
        >
          <KeyboardIcon width={18} height={18} />
        </button>
        <button
          type="submit"
          disabled={!canSend}
          aria-label="Send message"
          className="flex h-9 w-9 shrink-0 items-center justify-center rounded-xl bg-accent text-paper transition-opacity disabled:opacity-30"
        >
          <ArrowUpIcon />
        </button>
      </form>
    </div>
  );
}