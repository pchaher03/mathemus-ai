import StatusIndicator from "./StatusIndicator";

export default function Header({ health, onNewSession, canStartNew }) {
  return (
    <header className="sticky top-0 z-10 border-b border-line bg-paper/90 backdrop-blur">
      <div className="mx-auto flex h-14 max-w-3xl items-center justify-between px-5">
        <div className="flex items-baseline gap-3">
          <span className="font-serif text-xl tracking-tight text-ink">Mathema</span>
          <span className="hidden text-sm text-ink-faint sm:inline">Socratic math tutor</span>
        </div>

        <div className="flex items-center gap-2">
          <StatusIndicator state={health.state} model={health.model} onRefresh={health.refresh} />
          <button
            type="button"
            onClick={onNewSession}
            disabled={!canStartNew}
            className="rounded-md border border-line bg-surface px-3 py-1.5 text-sm text-ink transition-colors hover:border-ink-faint disabled:cursor-not-allowed disabled:opacity-50"
          >
            New session
          </button>
        </div>
      </div>
    </header>
  );
}
