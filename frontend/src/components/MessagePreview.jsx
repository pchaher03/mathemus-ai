import MathText from "./MathText";

// Shows the draft exactly as it will appear in the conversation once sent.
export default function MessagePreview({ text }) {
  return (
    <div className="rounded-2xl border border-dashed border-line bg-surface/60 px-4 py-2.5" aria-live="polite">
      <p className="mb-1 text-xs font-medium tracking-wider text-ink-faint uppercase">Preview</p>
      <div className="max-h-32 overflow-y-auto text-[15px] leading-relaxed whitespace-pre-wrap text-ink">
        <MathText text={text} />
      </div>
    </div>
  );
}