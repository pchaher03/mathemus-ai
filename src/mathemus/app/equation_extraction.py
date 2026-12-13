"""Pull 'lhs = rhs' equations out of free-form student text."""

import re

_NON_VARIABLE_LETTERS = {"a", "A", "I"}  # read as English words, not variables
_TRAILING_PUNCT = ".,;:?!"


def _is_math_token(tok: str) -> bool:
    """True for tokens like 3x, 2.5, +, (x, x/4 -- False for words like 'got' or 'to'."""
    if not tok or not re.fullmatch(r"[0-9A-Za-z.+\-*/^()]+", tok):
        return False
    if re.search(r"[A-Za-z]{2,}", tok):  # multi-letter run => English word
        return False
    return tok not in _NON_VARIABLE_LETTERS


def _collect_left(tokens: list[str], eq_index: int) -> list[str]:
    """Math-like tokens directly left of the '=', returned in reading order."""
    collected: list[str] = []
    for tok in reversed(tokens[:eq_index]):
        cleaned = tok.rstrip(_TRAILING_PUNCT)
        if not _is_math_token(cleaned):
            break
        collected.append(cleaned)
    collected.reverse()
    return collected


def _collect_right(tokens: list[str], eq_index: int) -> list[str]:
    """Math-like tokens directly right of the '='."""
    collected: list[str] = []
    for raw in tokens[eq_index + 1:]:
        cleaned = raw.rstrip(_TRAILING_PUNCT)
        if not _is_math_token(cleaned):
            break
        collected.append(cleaned)
        if cleaned != raw:  # trailing sentence punctuation ends the equation
            break
    return collected


def extract_equations(text: str) -> list[str]:
    """Find 'lhs = rhs' by walking outward from each '=' while tokens look like math."""
    normalized = re.sub(r"\s*=\s*", " = ", text.replace("$", " "))
    tokens = normalized.split()

    equations: list[str] = []
    for i, tok in enumerate(tokens):
        if tok != "=":
            continue
        left = _collect_left(tokens, i)
        right = _collect_right(tokens, i)
        if left and right:
            equations.append(f"{' '.join(left)} = {' '.join(right)}")
    return equations