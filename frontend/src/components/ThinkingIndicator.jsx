// Placeholder shown while the tutor's reply is on its way.

export default function ThinkingIndicator() {
  return (
    <div role="status" aria-live="polite">
      <p className="mb-1.5 text-xs font-medium tracking-wider text-accent uppercase">Tutor</p>
      <div className="flex items-center gap-1.5 py-2" aria-label="Tutor is thinking">
        {[0, 150, 300].map((delay) => (
          <span
            key={delay}
            className="h-1.5 w-1.5 animate-pulse rounded-full bg-ink-faint"
            style={{ animationDelay: `${delay}ms` }}
          />
        ))}
      </div>
    </div>
  );
}
