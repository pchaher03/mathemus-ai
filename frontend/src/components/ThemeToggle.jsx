import { MoonIcon, SunIcon } from "./Icons";

// Switches between the light "paper" theme and the dark "chalkboard" theme.
export default function ThemeToggle({ theme, onToggle }) {
  const label = theme === "dark" ? "Switch to light mode" : "Switch to chalkboard mode";

  return (
    <button
      type="button"
      onClick={onToggle}
      title={label}
      aria-label={label}
      className="rounded-md p-2 text-ink-muted transition-colors hover:bg-line/50 hover:text-ink"
    >
      {theme === "dark" ? <SunIcon /> : <MoonIcon />}
    </button>
  );
}