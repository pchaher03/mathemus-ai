import { useCallback, useState } from "react";

/**
 * Remembers whether the user accepted the privacy notice (components/PrivacyNotice.jsx).
 *
 * Bump NOTICE_VERSION whenever you change what the notice says: everyone who
 * accepted an older version will be asked again.
 */
export const NOTICE_VERSION = "2026-12-11";
const STORAGE_KEY = "mathemus-privacy-accepted";

export function usePrivacyConsent() {
  const [accepted, setAccepted] = useState(() => localStorage.getItem(STORAGE_KEY) === NOTICE_VERSION);

  const accept = useCallback(() => {
    localStorage.setItem(STORAGE_KEY, NOTICE_VERSION);
    setAccepted(true);
  }, []);

  return { accepted, accept };
}