from src.mathema.app.math_verifier import equations_equivalent, expressions_equivalent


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
