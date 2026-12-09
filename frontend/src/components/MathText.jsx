import katex from "katex";

/**
 * Renders plain text that may contain LaTeX.
 * Supported delimiters:
 *   $$ … $$  and  \[ … \]   → display (block) math
 *   \( … \)  and  $ … $     → inline math
 * Anything that fails to parse is shown as the original text.
 */

// Order matters: $$ and \[ \] first, then \( \), then single $.
// The single-$ rule skips prices like "$5" (no closing $ followed by a digit).
const MATH_TOKEN_RE =
  /(\$\$[\s\S]+?\$\$|\\\[[\s\S]+?\\\]|\\\([\s\S]+?\\\)|\$(?!\s)(?:[^$\n]*?[^\s$])?\$(?!\d))/g;

export default function MathText({ text }) {
  const parts = (text ?? "").split(MATH_TOKEN_RE);

  return parts.map((part, index) => {
    if (!part) return null;

    const token = parseMathToken(part);
    const html = token && renderLatex(token.tex, token.display);
    if (!html) return <span key={index}>{part}</span>;

    return token.display ? (
      <div key={index} className="my-3 overflow-x-auto" dangerouslySetInnerHTML={{ __html: html }} />
    ) : (
      <span key={index} dangerouslySetInnerHTML={{ __html: html }} />
    );
  });
}

/** Returns { tex, display } if `part` is a delimited math token, otherwise null. */
function parseMathToken(part) {
  const forms = [
    { open: "$$", close: "$$", display: true },
    { open: "\\[", close: "\\]", display: true },
    { open: "\\(", close: "\\)", display: false },
    { open: "$", close: "$", display: false },
  ];

  for (const { open, close, display } of forms) {
    const longEnough = part.length > open.length + close.length;
    if (longEnough && part.startsWith(open) && part.endsWith(close)) {
      return { tex: part.slice(open.length, -close.length).trim(), display };
    }
  }
  return null;
}

function renderLatex(tex, displayMode) {
  try {
    return katex.renderToString(tex, { displayMode, throwOnError: false });
  } catch {
    return null;
  }
}
