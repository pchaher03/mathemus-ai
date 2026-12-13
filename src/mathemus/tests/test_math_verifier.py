from src.mathemus.app.math_verifier import equations_equivalent, expressions_equivalent


def test_valid_equation_step_is_equivalent() -> None:
    assert equations_equivalent("3x - 4 = 11", "3x = 15") is True


def test_unbalanced_division_step_is_not_equivalent() -> None:
    # Student divided left side by 2, forgot right side (17 -> 8.5)
    assert equations_equivalent("2x + 5 = 17", "x + 2.5 = 17") is False


def test_valid_balanced_division_step_is_equivalent() -> None:
    assert equations_equivalent("2x + 5 = 17", "x + 2.5 = 8.5") is True


def test_negative_distribution_equivalent() -> None:
    assert expressions_equivalent("-2(3x - 1)", "-6x + 2") is True
    assert expressions_equivalent("-2(3x - 1)", "-6x - 2") is False


def test_unparseable_input_returns_none() -> None:
    assert equations_equivalent("not an equation", "3x = 15") is None


def test_python_code_is_never_evaluated() -> None:
    payload = "__import__(chr(111)+chr(115)).system(chr(105)+chr(100))"
    assert expressions_equivalent(payload, "x") is None


def test_power_tower_is_refused_quickly() -> None:
    assert equations_equivalent("x = 9^9^9^9", "x = 1") is None


def test_huge_expansion_is_refused() -> None:
    assert expressions_equivalent("(x+y+1)^6(x+y+2)^6(x+y+3)^6", "x") is None


def test_sympy_names_are_plain_variables() -> None:
    assert expressions_equivalent("2E + E", "3E") is True