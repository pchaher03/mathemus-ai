import { useState } from "react";
import { ThumbDownIcon, ThumbUpIcon } from "./Icons";

/**
 * "Helpful / Not helpful" buttons under a tutor reply.
 * "Not helpful" opens a short note field so the reviewer knows what went wrong.
 * Ratings go to the backend's review log (POST /feedback).
 */
export default function FeedbackControls({ message, onRate }) {
  const [isWritingNote, setIsWritingNote] = useState(false);
  const [note, setNote] = useState("");
  const [isSaving, setIsSaving] = useState(false);
  const [error, setError] = useState(null);

  const rating = message.feedback?.rating;

  async function submit(newRating, comment = "") {
    setIsSaving(true);
    setError(null);
    try {
      await onRate(message, newRating, comment);
      setIsWritingNote(false);
      setNote("");
    } catch {
      setError("Could not save feedback. Try again.");
    } finally {
      setIsSaving(false);
    }
  }

  return (
    <div className="mt-3">
      <div className="flex items-center gap-1 text-ink-faint">
        <RatingButton label="Helpful" active={rating === "up"} disabled={isSaving} onClick={() => submit("up")}>
          <ThumbUpIcon />
        </RatingButton>
        <RatingButton
          label="Not helpful"
          active={rating === "down" || isWritingNote}
          disabled={isSaving}
          onClick={() => setIsWritingNote((open) => !open)}
        >
          <ThumbDownIcon />
        </RatingButton>

        {rating && !isWritingNote && (
          <span className="ml-2 text-xs">{rating === "up" ? "Thanks for the feedback" : "Flagged for review"}</span>
        )}
        {error && <span className="ml-2 text-xs text-danger">{error}</span>}
      </div>

      {isWritingNote && (
        <form
          className="mt-2 flex max-w-md items-center gap-2"
          onSubmit={(event) => {
            event.preventDefault();
            submit("down", note);
          }}
        >
          <input
            type="text"
            autoFocus
            value={note}
            maxLength={1000}
            onChange={(event) => setNote(event.target.value)}
            onKeyDown={(event) => event.key === "Escape" && setIsWritingNote(false)}
            placeholder="What went wrong? (optional)"
            className="min-w-0 flex-1 rounded-md border border-line bg-surface px-3 py-1.5 font-sans text-sm text-ink placeholder:text-ink-faint focus:border-ink-faint focus:outline-none"
          />
          <button
            type="submit"
            disabled={isSaving}
            className="rounded-md bg-ink px-3 py-1.5 font-sans text-sm text-paper disabled:opacity-50"
          >
            Send
          </button>
        </form>
      )}
    </div>
  );
}

function RatingButton({ label, active, disabled, onClick, children }) {
  return (
    <button
      type="button"
      title={label}
      aria-label={label}
      aria-pressed={active}
      disabled={disabled}
      onClick={onClick}
      className={`rounded-md p-1.5 transition-colors hover:bg-line/60 hover:text-ink ${active ? "text-ink" : ""}`}
    >
      {children}
    </button>
  );
}
