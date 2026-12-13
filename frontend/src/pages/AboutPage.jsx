import { ThumbDownIcon, ThumbUpIcon } from "../components/Icons";

/**
 * About page, opened by clicking "Mathemus AI" in the header (#/about).
 * All the copy lives in this file; edit the text freely.
 */
export default function AboutPage() {
  return (
    <article className="mx-auto max-w-xl py-14 sm:py-20">
      <p className="text-xs font-medium tracking-wider text-accent uppercase">About</p>
      <h1 className="mt-2 font-display text-5xl leading-tight font-semibold text-ink sm:text-6xl">
        Learning math by thinking it through
      </h1>
      <p className="mt-5 text-lg leading-relaxed text-ink-muted">
        Mathemus AI is a tool for powering human learning in mathematics. It does not solve problems for you. It asks the
        kind of questions a good teacher would, so you do the reasoning and keep the understanding.
      </p>

      <Section title="Why it asks instead of answers">
        <p>
          Reading a finished solution feels like learning, but most of it is forgotten by the next day. Finding the
          next step yourself is what sticks. Mathemus AI follows the Socratic method: it figures out where you are stuck,
          gives a small nudge or a question, and lets you take the step.
        </p>
      </Section>

      <Section title="How it works">
        <ul className="space-y-3">
          <Bullet>
            <strong className="font-semibold text-ink">A small, local model</strong> trained for Socratic tutoring
            writes the replies.
          </Bullet>
          <Bullet>
            <strong className="font-semibold text-ink">A math checker</strong> verifies the algebra in your message, so
            the tutor does not praise a step that is wrong.
          </Bullet>
          <Bullet>
            <strong className="font-semibold text-ink">Short reference notes</strong> on common topics and mistakes are
            added when they are relevant.
          </Bullet>
        </ul>
      </Section>

      <Section title="This version is an experiment">
        <p>
          Mathemus AI is a research project. This version exists to learn which kinds of hints actually help people learn,
          and that takes real data from real sessions.
        </p>
        <div className="mt-5 rounded-xl border border-line bg-surface p-5">
          <p className="text-sm font-semibold text-ink">What is collected</p>
          <ul className="mt-3 space-y-2 text-[15px]">
            <Bullet>
              Only when you rate a reply: your message, the tutor&apos;s reply, your rating and your note.
            </Bullet>
            <Bullet>No account, name or email. Conversations you don&apos;t rate are not saved.</Bullet>
            <Bullet>Every rating is reviewed by a person before it is used.</Bullet>
          </ul>
        </div>
      </Section>

      <Section title="How you can help">
        <p>Under every tutor reply there are two small buttons. Using them is the most useful thing you can do.</p>
        <dl className="mt-5 space-y-4">
          <FeedbackExample icon={<ThumbUpIcon />} label="Helpful">
            The hint made you think and you could take the next step.
          </FeedbackExample>
          <FeedbackExample icon={<ThumbDownIcon />} label="Not helpful">
            It gave the answer away, was confusing, or got the math wrong. Add a short note saying what happened.
          </FeedbackExample>
        </dl>
      </Section>

      <a
        href="#/"
        className="mt-14 inline-flex items-center rounded-xl bg-accent px-5 py-2.5 text-[15px] font-medium text-paper transition-opacity hover:opacity-90"
      >
        Start a session
      </a>
    </article>
  );
}

function Section({ title, children }) {
  return (
    <section className="mt-12 border-t border-line pt-8">
      <h2 className="text-xl font-semibold text-ink">{title}</h2>
      <div className="mt-3 text-base leading-relaxed text-ink-muted">{children}</div>
    </section>
  );
}

function Bullet({ children }) {
  return (
    <li className="flex gap-3">
      <span className="mt-[0.6em] h-1.5 w-1.5 shrink-0 rounded-full bg-accent" aria-hidden="true" />
      <span>{children}</span>
    </li>
  );
}

function FeedbackExample({ icon, label, children }) {
  return (
    <div className="flex gap-4">
      <dt className="flex h-9 w-9 shrink-0 items-center justify-center rounded-lg border border-line bg-surface text-ink">
        {icon}
        <span className="sr-only">{label}</span>
      </dt>
      <dd>
        <span className="font-semibold text-ink">{label}.</span> {children}
      </dd>
    </div>
  );
}