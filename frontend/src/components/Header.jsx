import StatusIndicator from "./StatusIndicator";
import ThemeToggle from "./ThemeToggle";

export default function Header({ route, health, theme, onToggleTheme, onNewSession, canStartNew }) {
  return (
    <header className="sticky top-0 z-10 border-b border-line bg-paper/90 backdrop-blur">
      <div className="mx-auto flex h-14 max-w-3xl items-center justify-between px-5">
        <div className="flex items-baseline gap-3">
          {/* The title opens the About page. */}
          <a
            href="#/about"
            title="About Mathemus AI"
            aria-current={route === "about" ? "page" : undefined}
            className="rounded-sm font-display text-3xl leading-none font-semibold text-ink transition-colors hover:text-accent"
          >
            Mathemus AI
          </a>
          {route === "about" ? (
            <a href="#/" className="hidden text-sm whitespace-nowrap text-ink-muted transition-colors hover:text-ink sm:inline">
              ← Back to chat
            </a>
          ) : (
            <span className="hidden text-sm text-ink-faint sm:inline">Socratic math tutor</span>
          )}
        </div>

        <div className="flex items-center gap-1 sm:gap-2">
          <StatusIndicator state={health.state} model={health.model} onRefresh={health.refresh} />
          <ThemeToggle theme={theme} onToggle={onToggleTheme} />
          <button
            type="button"
            onClick={onNewSession}
            disabled={!canStartNew}
            className="rounded-md border border-line bg-surface px-3 py-1.5 text-sm whitespace-nowrap text-ink transition-colors hover:border-ink-faint disabled:cursor-not-allowed disabled:opacity-50"
          >
            New session
          </button>
        </div>
      </div>
    </header>
  );
}