import { useEffect, useRef } from "react";

// How close to the bottom (px) still counts as "at the bottom".
const NEAR_BOTTOM_PX = 150;

/**
 * Keeps the page scrolled to the very bottom while the user is reading the newest
 * messages, and leaves the page alone once they scroll up to read older ones.
 *
 * It scrolls the whole window to its full height, so the last message ends up above
 * the sticky input box instead of behind it. A ResizeObserver also catches anything
 * that grows the page after the fact: a new reply, KaTeX finishing its layout,
 * the math keyboard or preview opening.
 *
 * `sentCount` should change whenever the user sends a message. Sending always
 * jumps back to the bottom, even if the user had scrolled up.
 */
export function useStickToBottom(sentCount) {
  const isAtBottom = useRef(true);

  // Track whether the user is at the bottom.
  useEffect(() => {
    function handleScroll() {
      const distance = document.documentElement.scrollHeight - window.scrollY - window.innerHeight;
      isAtBottom.current = distance < NEAR_BOTTOM_PX;
    }
    window.addEventListener("scroll", handleScroll, { passive: true });
    return () => window.removeEventListener("scroll", handleScroll);
  }, []);

  // When the page grows and the user was at the bottom, follow it.
  useEffect(() => {
    const observer = new ResizeObserver(() => {
      if (isAtBottom.current) scrollToBottom();
    });
    observer.observe(document.body);
    return () => observer.disconnect();
  }, []);

  // The user just sent a message: always show it.
  useEffect(() => {
    isAtBottom.current = true;
    scrollToBottom();
  }, [sentCount]);
}

function scrollToBottom() {
  // Instant rather than smooth: a smooth scroll is interrupted when the page
  // grows again mid-animation, which is what left the view short before.
  window.scrollTo({ top: document.documentElement.scrollHeight, behavior: "instant" });
}