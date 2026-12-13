import { useEffect, useRef } from "react";

/**
 * Privacy notice shown over the chat until the user agrees.
 * It is only rendered on the chat page, so the About page stays readable without agreeing.
 *
 * Uses the native <dialog> element: showModal() makes the rest of the page inert
 * and keeps keyboard focus inside the notice. Escape is disabled on purpose,
 * because the only way forward is to agree.
 *
 * If you change this text, bump NOTICE_VERSION in hooks/usePrivacyConsent.js.
 */
export default function PrivacyNotice({ onAccept }) {
  const dialogRef = useRef(null);
  const agreeButtonRef = useRef(null);

  useEffect(() => {
    const dialog = dialogRef.current;
    if (!dialog.open) dialog.showModal();
    agreeButtonRef.current.focus(); // start on the main action, not the link
    return () => dialog.close();
  }, []);

  return (
    <dialog
      ref={dialogRef}
      aria-labelledby="privacy-title"
      onCancel={(event) => event.preventDefault()} // ignore Escape
      className="m-auto w-[calc(100%-2.5rem)] max-w-lg rounded-2xl border border-line bg-surface p-0 text-ink shadow-xl backdrop:bg-black/40 backdrop:backdrop-blur-sm"
    >
      <div className="p-6 sm:p-8">
        <p className="text-xs font-medium tracking-wider text-accent uppercase">Privacy</p>
        <h2 id="privacy-title" className="mt-1 font-display text-4xl leading-tight font-semibold">
          Before you start
        </h2>
        <p className="mt-3 leading-relaxed text-ink-muted">
          Mathemus AI is a research experiment about how people learn math. Here is what happens with what you write.
        </p>

        <ul className="mt-5 space-y-3 text-[15px] leading-relaxed text-ink-muted">
          <Point>
            <strong className="font-semibold text-ink">Conversations are not saved</strong> unless you rate a reply.
          </Point>
          <Point>
            <strong className="font-semibold text-ink">When you rate a reply,</strong> your message, the tutor&apos;s
            reply, your rating and your note are saved to study which hints help people learn.
          </Point>
          <Point>
            <strong className="font-semibold text-ink">No account, name or email</strong> is collected. Please don&apos;t
            type personal information in your messages.
          </Point>
          <Point>
            <strong className="font-semibold text-ink">Replies come from an AI model</strong> and can be wrong.
          </Point>
        </ul>

        <div className="mt-8 flex flex-col-reverse items-stretch gap-3 sm:flex-row sm:items-center sm:justify-between">
          <a href="#/about" className="rounded-sm text-center text-sm text-ink-muted underline-offset-4 hover:text-ink hover:underline">
            Read more about Mathemus AI
          </a>
          <button
            ref={agreeButtonRef}
            type="button"
            onClick={onAccept}
            className="rounded-xl bg-accent px-5 py-2.5 text-[15px] font-medium text-paper transition-opacity hover:opacity-90"
          >
            I agree, start
          </button>
        </div>
      </div>
    </dialog>
  );
}

function Point({ children }) {
  return (
    <li className="flex gap-3">
      <span className="mt-[0.6em] h-1.5 w-1.5 shrink-0 rounded-full bg-accent" aria-hidden="true" />
      <span>{children}</span>
    </li>
  );
}