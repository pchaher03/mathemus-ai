import { useEffect, useState } from "react";

/**
 * True when the page is scrolled more than `threshold` pixels above the bottom.
 * Used to show the "jump to latest" button only when the newest message is out of view.
 */
export function useIsScrolledUp(threshold = 240) {
  const [isScrolledUp, setIsScrolledUp] = useState(false);

  useEffect(() => {
    function update() {
      const distanceFromBottom = document.documentElement.scrollHeight - window.scrollY - window.innerHeight;
      setIsScrolledUp(distanceFromBottom > threshold);
    }

    window.addEventListener("scroll", update, { passive: true });
    window.addEventListener("resize", update);
    return () => {
      window.removeEventListener("scroll", update);
      window.removeEventListener("resize", update);
    };
  }, [threshold]);

  return isScrolledUp;
}