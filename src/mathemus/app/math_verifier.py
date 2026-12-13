from __future__ import annotations

import re
import string

import sympy as sp
from sympy.parsing.sympy_parser import (
    convert_xor,
    implicit_multiplication_application,
    parse_expr,
    standard_transformations,
)

_TRANSFORMS = standard_transformations + (
    implicit_multiplication_application,
    convert_xor,
)

# SECURITY: parse_expr() uses eval(), so only text that looks like school algebra may reach it.
_MAX_EXPR_CHARS = 80
_ALLOWED_RE = re.compile(r"[0-9a-zA-Z+\-*/^(). ]+")
_MAX_EXPONENT = 6
_MAX_TERMS = 500  # upper bound on terms after expanding; stops CPU-burning inputs
# Every single letter is a plain variable, so E, I, N, S, Q never reach SymPy built-ins.
_LETTERS = {c: sp.Symbol(c) for c in string.ascii_letters}


def _looks_safe(text: str) -> bool:
    """True only for short algebra: digits, single letters, + - * / ^ ( ) . and spaces."""
    if len(text) > _MAX_EXPR_CHARS or not _ALLOWED_RE.fullmatch(text):
        return False
    if re.search(r"[A-Za-z]{2,}", text):  # any name (chr, eval, __import__, sin...) => not checked
        return False
    if re.search(r"\.(?!\d)", text):  # a dot only inside a number like 2.5, never x.attr
        return False
    return True


def _term_bound(e: sp.Basic) -> int:
    """Upper bound on how many terms e has once fully expanded."""
    if e.is_Add:
        return sum(_term_bound(a) for a in e.args)
    if e.is_Mul:
        total = 1
        for a in e.args:
            total *= _term_bound(a)
            if total > _MAX_TERMS:
                return total
        return total
    if e.is_Pow and e.args[1].is_Integer:
        return _term_bound(e.args[0]) ** min(abs(int(e.args[1])), _MAX_EXPONENT)
    return 1


def _small_powers_only(expr: sp.Basic) -> bool:
    """No towers like 9^9^9 and no exponent bigger than _MAX_EXPONENT."""
    for p in expr.atoms(sp.Pow):
        base, exp = p.args
        if exp.has(sp.Pow) or base.has(sp.Pow):
            return False
        if exp.is_Number and abs(exp) > _MAX_EXPONENT:
            return False
    return True


def _safe_parse_expr(text: str) -> sp.Expr | None:
    """Parse an algebraic expression string into a SymPy expression, or None if invalid or unsafe."""
    stripped = text.strip()
    cleaned = stripped.replace("^", "**")
    if not cleaned or "=" in cleaned or not _looks_safe(stripped):
        return None
    try:
        # Parse without evaluating first, so huge inputs are refused before any work is done.
        unevaluated = parse_expr(
            cleaned, transformations=_TRANSFORMS, evaluate=False, local_dict=dict(_LETTERS)
        )
        if not _small_powers_only(unevaluated) or _term_bound(unevaluated) > _MAX_TERMS:
            return None
        parsed = parse_expr(
            cleaned, transformations=_TRANSFORMS, evaluate=True, local_dict=dict(_LETTERS)
        )
        return sp.sympify(parsed)
    except (sp.SympifyError, SyntaxError, TypeError, ValueError, ZeroDivisionError, AttributeError):
        return None


def _equation_residual(equation: str) -> sp.Expr | None:
    """Convert 'lhs = rhs' into simplified expression 'lhs - rhs'."""
    parts = equation.split("=")
    if len(parts) != 2:
        return None

    lhs_str, rhs_str = parts[0].strip(), parts[1].strip()
    if not lhs_str or not rhs_str:
        return None

    # Allow implicit multiplication like 3x or 2(x + 1)
    lhs_str = re.sub(r"(\d)([a-zA-Z(])", r"\1*\2", lhs_str)
    rhs_str = re.sub(r"(\d)([a-zA-Z(])", r"\1*\2", rhs_str)

    lhs = _safe_parse_expr(lhs_str)
    rhs = _safe_parse_expr(rhs_str)
    if lhs is None or rhs is None:
        return None

    return sp.simplify(lhs - rhs)


def expressions_equivalent(expr_a: str, expr_b: str) -> bool | None:
    """Return True/False if both expressions parse; None if either cannot be parsed."""
    norm_a = re.sub(r"(\d)([a-zA-Z(])", r"\1*\2", expr_a.strip())
    norm_b = re.sub(r"(\d)([a-zA-Z(])", r"\1*\2", expr_b.strip())

    parsed_a = _safe_parse_expr(norm_a)
    parsed_b = _safe_parse_expr(norm_b)
    if parsed_a is None or parsed_b is None:
        return None

    try:
        diff = sp.simplify(sp.expand(parsed_a) - sp.expand(parsed_b))
        return bool(diff == 0)
    except (sp.SympifyError, TypeError, ValueError):
        return None


def equations_equivalent(eq_a: str, eq_b: str) -> bool | None:
    """Check whether two linear/algebraic equations are equivalent (same zero-form up to scale)."""
    res_a = _equation_residual(eq_a)
    res_b = _equation_residual(eq_b)
    if res_a is None or res_b is None:
        return None

    if res_a == 0 and res_b == 0:
        return True
    if res_a == 0 or res_b == 0:
        return False

    try:
        ratio = sp.simplify(res_a / res_b)
        # If res_a is a non-zero constant multiple of res_b, they have the exact same solution set
        return bool(ratio.is_number and ratio != 0)
    except (sp.SympifyError, TypeError, ValueError, ZeroDivisionError):
        return None
