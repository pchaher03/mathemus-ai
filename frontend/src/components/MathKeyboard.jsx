import katex from "katex";
import { useState } from "react";

/**
 * On-screen math keyboard, opened from the composer.
 *
 * Each key has:
 *   label  – LaTeX shown on the key (rendered with KaTeX)
 *   before – text inserted before the cursor
 *   after  – text inserted after the cursor (optional)
 *   title  – tooltip / screen reader name
 *
 * Add or change keys here; nothing else needs to change.
 */
const KEY_GROUPS = [
  {
    name: "Basic",
    keys: [
      { label: "x^2", before: "^{2}", title: "Squared" },
      { label: "x^{\\square}", before: "^{", after: "}", title: "Power" },
      { label: "x_{\\square}", before: "_{", after: "}", title: "Subscript" },
      { label: "\\frac{\\square}{\\square}", before: "\\frac{", after: "}{}", title: "Fraction" },
      { label: "\\sqrt{\\square}", before: "\\sqrt{", after: "}", title: "Square root" },
      { label: "\\sqrt[n]{\\square}", before: "\\sqrt[", after: "]{}", title: "nth root" },
      { label: "(\\,)", before: "(", after: ")", title: "Parentheses" },
      { label: "|\\,|", before: "|", after: "|", title: "Absolute value" },
      { label: "\\times", before: "\\times ", title: "Times" },
      { label: "\\div", before: "\\div ", title: "Divide" },
      { label: "\\cdot", before: "\\cdot ", title: "Dot" },
      { label: "\\pm", before: "\\pm ", title: "Plus or minus" },
      { label: "=", before: "=", title: "Equals" },
      { label: "\\neq", before: "\\neq ", title: "Not equal" },
      { label: "<", before: "<", title: "Less than" },
      { label: ">", before: ">", title: "Greater than" },
      { label: "\\le", before: "\\le ", title: "Less than or equal" },
      { label: "\\ge", before: "\\ge ", title: "Greater than or equal" },
    ],
  },
  {
    name: "Functions",
    keys: [
      { label: "\\sin", before: "\\sin(", after: ")", title: "Sine" },
      { label: "\\cos", before: "\\cos(", after: ")", title: "Cosine" },
      { label: "\\tan", before: "\\tan(", after: ")", title: "Tangent" },
      { label: "\\sin^{-1}", before: "\\sin^{-1}(", after: ")", title: "Inverse sine" },
      { label: "\\cos^{-1}", before: "\\cos^{-1}(", after: ")", title: "Inverse cosine" },
      { label: "\\tan^{-1}", before: "\\tan^{-1}(", after: ")", title: "Inverse tangent" },
      { label: "\\log", before: "\\log(", after: ")", title: "Logarithm" },
      { label: "\\log_{\\square}", before: "\\log_{", after: "}()", title: "Logarithm with base" },
      { label: "\\ln", before: "\\ln(", after: ")", title: "Natural logarithm" },
      { label: "e^{\\square}", before: "e^{", after: "}", title: "e to the power" },
      { label: "x^\\circ", before: "^\\circ", title: "Degrees" },
      { label: "f(x)", before: "f(", after: ")", title: "Function" },
      { label: "\\lim", before: "\\lim_{x \\to ", after: "}", title: "Limit" },
      { label: "\\sum", before: "\\sum_{", after: "}^{}", title: "Sum" },
      { label: "\\int", before: "\\int ", after: " \\, dx", title: "Integral" },
      { label: "\\frac{d}{dx}", before: "\\frac{d}{dx}", title: "Derivative" },
    ],
  },
  {
    name: "Symbols",
    keys: [
      { label: "\\pi", before: "\\pi ", title: "Pi" },
      { label: "\\theta", before: "\\theta ", title: "Theta" },
      { label: "\\alpha", before: "\\alpha ", title: "Alpha" },
      { label: "\\beta", before: "\\beta ", title: "Beta" },
      { label: "\\Delta", before: "\\Delta ", title: "Delta" },
      { label: "\\infty", before: "\\infty ", title: "Infinity" },
      { label: "\\approx", before: "\\approx ", title: "Approximately" },
      { label: "\\Rightarrow", before: "\\Rightarrow ", title: "Implies" },
      { label: "\\angle", before: "\\angle ", title: "Angle" },
      { label: "\\perp", before: "\\perp ", title: "Perpendicular" },
      { label: "\\parallel", before: "\\parallel ", title: "Parallel" },
      { label: "\\%", before: "\\%", title: "Percent" },
      { label: "\\in", before: "\\in ", title: "Element of" },
      { label: "\\mathbb{R}", before: "\\mathbb{R}", title: "Real numbers" },
    ],
  },
];

export default function MathKeyboard({ onInsert }) {
  const [activeGroup, setActiveGroup] = useState(KEY_GROUPS[0].name);
  const group = KEY_GROUPS.find((g) => g.name === activeGroup);

  return (
    <div className="rounded-2xl border border-line bg-surface p-2" aria-label="Math keyboard">
      <div className="mb-2 flex gap-1" role="tablist">
        {KEY_GROUPS.map(({ name }) => (
          <button
            key={name}
            type="button"
            role="tab"
            aria-selected={name === activeGroup}
            onClick={() => setActiveGroup(name)}
            className={`rounded-md px-3 py-1 text-sm transition-colors ${
              name === activeGroup ? "bg-accent-soft text-ink" : "text-ink-muted hover:text-ink"
            }`}
          >
            {name}
          </button>
        ))}
      </div>

      <div className="grid grid-cols-6 gap-1 sm:grid-cols-9">
        {group.keys.map((key) => (
          <button
            key={key.title}
            type="button"
            title={key.title}
            aria-label={key.title}
            // Keep focus (and the cursor position) in the text box.
            onMouseDown={(event) => event.preventDefault()}
            onClick={() => onInsert(key)}
            className="flex h-10 items-center justify-center rounded-lg border border-line/70 bg-paper text-ink transition-colors hover:border-ink-faint hover:bg-accent-soft"
          >
            <span dangerouslySetInnerHTML={{ __html: renderKeyLabel(key.label) }} />
          </button>
        ))}
      </div>
    </div>
  );
}

// Labels never change, so render each one only once.
const labelCache = new Map();
function renderKeyLabel(tex) {
  if (!labelCache.has(tex)) {
    labelCache.set(tex, katex.renderToString(tex, { throwOnError: false }));
  }
  return labelCache.get(tex);
}