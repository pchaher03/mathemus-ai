from __future__ import annotations

import re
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


def _safe_parse_expr(text: str) -> sp.Expr | None:
    """Parse an algebraic expression string into a SymPy expression, or None if invalid."""
    cleaned = text.strip().replace("^", "**")
    if not cleaned or "=" in cleaned:
        return None
    try:
        parsed = parse_expr(cleaned, transformations=_TRANSFORMS, evaluate=True)
        return sp.sympify(parsed)
    except (sp.SympifyError, SyntaxError, TypeError, ValueError, ZeroDivisionError):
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
