import katex from "katex";

// Order matters: $$ and \[ \] first, then \( \), then single $
const MATH_TOKEN_RE =
  /(\$\$[\s\S]+?\$\$|\\\[[\s\S]+?\\\]|\\\([\s\S]+?\\\)|\$(?!\s)(?:[^$\n]*?[^\s$])?\$(?!\d))/g;

function renderLatex(tex, displayMode) {
  try {
    return katex.renderToString(tex, { displayMode, throwOnError: false });
  } catch {
    return null;
  }
}

function parseToken(part) {
  if (part.startsWith("$$") && part.endsWith("$$") && part.length > 4)
    return { tex: part.slice(2, -2).trim(), display: true };
  if (part.startsWith("\\[") && part.endsWith("\\]"))
    return { tex: part.slice(2, -2).trim(), display: true };
  if (part.startsWith("\\(") && part.endsWith("\\)"))
    return { tex: part.slice(2, -2).trim(), display: false };
  if (part.startsWith("$") && part.endsWith("$") && part.length > 2)
    return { tex: part.slice(1, -1).trim(), display: false };
  return null;
}

export default function MathText({ text }) {
  const cleanedText = (text ?? "").replace(/^\n+/, "");
  const parts = cleanedText.split(MATH_TOKEN_RE);

  return (
    <>
      {parts.map((part, idx) => {
        if (!part) return null;

        const token = parseToken(part);
        if (!token) return <span key={idx}>{part}</span>;

        const html = renderLatex(token.tex, token.display);
        if (!html) return <span key={idx}>{part}</span>;

        return token.display ? (
          <div
            key={idx}
            className="my-2 overflow-x-auto"
            dangerouslySetInnerHTML={{ __html: html }}
          />
        ) : (
          <span key={idx} dangerouslySetInnerHTML={{ __html: html }} />
        );
      })}
    </>
  );
}