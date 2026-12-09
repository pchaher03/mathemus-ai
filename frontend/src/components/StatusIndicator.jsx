// Shows whether the backend and model are reachable. Click to check again.

const STATUS = {
  checking: { label: "Connecting", dot: "bg-warn animate-pulse" },
  ready: { label: "Online", dot: "bg-ok" },
  degraded: { label: "Model unavailable", dot: "bg-warn" },
  offline: { label: "Offline", dot: "bg-danger" },
};

export default function StatusIndicator({ state, model, onRefresh }) {
  const { label, dot } = STATUS[state];
  const tooltip = model ? `${label} · ${model}. Click to check again.` : `${label}. Click to check again.`;

  return (
    <button
      type="button"
      onClick={onRefresh}
      title={tooltip}
      className="inline-flex items-center gap-2 rounded-md px-2 py-1 text-sm text-ink-muted transition-colors hover:bg-line/50 hover:text-ink"
    >
      <span className={`h-2 w-2 rounded-full ${dot}`} />
      {label}
    </button>
  );
}
