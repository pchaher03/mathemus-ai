import { useCallback, useEffect, useState } from "react";
import { fetchHealth } from "../api/mathemusApi";

/**
 * Tracks whether the API and the local model (Ollama) are reachable.
 *
 * `state` is one of:
 *   "checking" – request in flight
 *   "ready"    – API and model both up
 *   "degraded" – API up, but Ollama unreachable
 *   "offline"  – API did not answer
 */
export function useBackendHealth() {
  const [health, setHealth] = useState({ state: "checking", model: null });

  // Initial check on page load. State already starts as "checking".
  useEffect(() => {
    fetchHealth().then(
      (response) => setHealth(toHealth(response)),
      () => setHealth(OFFLINE),
    );
  }, []);

  // Manual re-check, e.g. from the status button.
  const refresh = useCallback(async () => {
    setHealth((prev) => ({ ...prev, state: "checking" }));
    try {
      setHealth(toHealth(await fetchHealth()));
    } catch {
      setHealth(OFFLINE);
    }
  }, []);

  return { ...health, refresh };
}

const OFFLINE = { state: "offline", model: null };

/** Maps the raw /health response to what the UI needs. */
function toHealth(response) {
  return {
    state: response.ollama === "up" ? "ready" : "degraded",
    model: response.model ?? null,
  };
}
