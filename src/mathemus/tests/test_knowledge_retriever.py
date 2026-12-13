from pathlib import Path

from src.mathemus.app.knowledge_retriever import retrieve_relevant_notes


def test_retrieve_relevant_notes_matches_topic_and_indented_bullets(tmp_path: Path) -> None:
    note_file = tmp_path / "linear_equations.md"
    note_file.write_text(
        "# Linear Equations\n\n"
        "  - **Balancing:** Perform the same operation on both sides of the equation.\n"
        "- **Isolating variables:** Undo addition or subtraction before multiplication or division.\n"
        "- **Unrelated:** Geometry triangles have three interior angles.\n",
        encoding="utf-8",
    )

    results = retrieve_relevant_notes("How do I isolate x in an equation?", knowledge_dir=tmp_path)

    assert len(results) <= 2
    assert any("Balancing" in r or "isolate variables" in r for r in results)
    assert all("Geometry triangles" not in r for r in results)


def test_retrieve_relevant_notes_returns_empty_for_missing_dir(tmp_path: Path) -> None:
    missing = tmp_path / "does_not_exist"
    assert retrieve_relevant_notes("solve equation", knowledge_dir=missing) == []


def test_retrieve_relevant_notes_returns_empty_for_no_overlap(tmp_path: Path) -> None:
    note_file = tmp_path / "fractions.md"
    note_file.write_text("- Fractions represent parts of a whole.\n", encoding="utf-8")

    assert retrieve_relevant_notes("quadratic parabola vertex", knowledge_dir=tmp_path) == []
