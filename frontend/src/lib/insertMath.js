/**
 * Inserts a math snippet into the message text at the cursor.
 *
 * A snippet has two halves, `before` and `after`; the cursor ends up between them,
 * e.g. { before: "\\frac{", after: "}{}" } puts the cursor in the numerator.
 * Selected text is wrapped: select "x+1", press √, get \sqrt{x+1}.
 *
 * Messages use $…$ for inline math (see components/MathText.jsx). If the cursor is
 * not already inside a $…$ pair, the snippet is wrapped in $ signs automatically.
 *
 * Returns { text, cursor }: the new text and where to place the cursor.
 */
export function insertMath(text, selectionStart, selectionEnd, { before, after = "" }) {
  const selected = text.slice(selectionStart, selectionEnd);
  const inMath = isInsideInlineMath(text, selectionStart);

  const open = inMath ? before : "$" + before;
  const close = inMath ? after : after + "$";

  const newText = text.slice(0, selectionStart) + open + selected + close + text.slice(selectionEnd);
  const cursor = selectionStart + open.length + selected.length;
  return { text: newText, cursor };
}

/** True if an odd number of unescaped $ signs come before `position`. */
function isInsideInlineMath(text, position) {
  const dollarsBefore = text.slice(0, position).match(/(?<!\\)\$/g) ?? [];
  return dollarsBefore.length % 2 === 1;
}