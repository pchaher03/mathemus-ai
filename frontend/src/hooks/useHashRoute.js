import { useEffect, useState } from "react";

/**
 * Minimal router based on the URL hash, so no routing library is needed
 * and it works on any static host.
 *
 *   #/about  → "about"
 *   anything else → "chat"
 *
 * Links are plain <a href="#/about">; the browser back button works as usual.
 */
export function useHashRoute() {
  const [route, setRoute] = useState(() => routeFromHash(window.location.hash));

  useEffect(() => {
    function handleHashChange() {
      setRoute(routeFromHash(window.location.hash));
      window.scrollTo(0, 0);
    }
    window.addEventListener("hashchange", handleHashChange);
    return () => window.removeEventListener("hashchange", handleHashChange);
  }, []);

  return route;
}

function routeFromHash(hash) {
  return hash === "#/about" ? "about" : "chat";
}