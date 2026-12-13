import { useCallback, useState } from "react";

// Keep in sync with the inline script in index.html.
const STORAGE_KEY = "mathemus-theme";

/**
 * Light ("paper") / dark ("chalkboard") theme.
 * The theme is a data-theme attribute on <html>; styles/index.css swaps the colour
 * tokens based on it. index.html sets the initial value before React loads.
 */
export function useTheme() {
  const [theme, setTheme] = useState(() => document.documentElement.dataset.theme ?? "light");

  const toggle = useCallback(() => {
    const next = theme === "dark" ? "light" : "dark";
    document.documentElement.dataset.theme = next;
    localStorage.setItem(STORAGE_KEY, next);
    setTheme(next);
  }, [theme]);

  return { theme, toggle };
}