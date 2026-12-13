// Shown before the first message: explains the tutor and offers starter prompts.

const EXAMPLES = [
  "I need to solve 2x + 5 = 39 but I'm not sure where to start.",
  "Why does dividing by a fraction mean multiplying by its reciprocal?",
  "I expanded -(x - 3) and got -x - 3. Is that right?",
];

export default function EmptyState({ onPick }) {
  return (
    <div className="mx-auto max-w-xl pt-16 pb-8 sm:pt-24">
      <h1 className="font-display text-5xl leading-tight font-semibold text-ink sm:text-6xl">What are you working on?</h1>
      <p className="mt-3 text-base leading-relaxed text-ink-muted">
        Share a problem or the step you are stuck on. Mathemus AI will not hand you the answer. It asks questions that
        help you find it yourself.
      </p>

      <p className="mt-10 text-xs font-medium tracking-wider text-ink-faint uppercase">Try one of these</p>
      <ul className="mt-3 divide-y divide-line border-y border-line">
        {EXAMPLES.map((example) => (
          <li key={example}>
            <button
              type="button"
              onClick={() => onPick(example)}
              className="w-full py-3 text-left text-[15px] text-ink transition-colors hover:text-accent"
            >
              {example}
            </button>
          </li>
        ))}
      </ul>
    </div>
  );
}
