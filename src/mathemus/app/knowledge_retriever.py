from __future__ import annotations

from pathlib import Path
import re

DEFAULT_KNOWLEDGE_DIR = Path(__file__).resolve().parent.parent / "knowledge"
_STOPWORDS = {
    "a", "an", "and", "are", "as", "at", "be", "by", "do", "for", "from",
    "get", "how", "i", "if", "in", "is", "it", "me", "my", "of", "on", "or",
    "the", "to", "what", "when", "where", "which", "with", "you", "your",
}


def _tokenize(text: str) -> set[str]:
    tokens = re.findall(r"[a-z0-9]+", text.lower())
    return {t for t in tokens if len(t) > 1 and t not in _STOPWORDS}


def retrieve_relevant_notes(
    query: str,
    knowledge_dir: Path = DEFAULT_KNOWLEDGE_DIR,
    max_snippets: int = 2,
) -> list[str]:
    """Return top matching bullet/section snippets from local knowledge files."""
    if not knowledge_dir.exists() or not knowledge_dir.is_dir():
        return []

    query_tokens = _tokenize(query)
    if not query_tokens:
        return []

    scored: list[tuple[int, str]] = []
    for path in sorted(knowledge_dir.glob("*.md")) + sorted(knowledge_dir.glob("*.txt")):
        content = path.read_text(encoding="utf-8")
        # Split into bullet items or non-empty paragraphs
        chunks = [
            line.lstrip().lstrip("-* ").strip()
            for line in content.splitlines()
            if line.strip() and not line.strip().startswith("#")
        ]
        for chunk in chunks:
            chunk_tokens = _tokenize(chunk)
            overlap = len(query_tokens & chunk_tokens)
            if overlap > 0:
                scored.append((overlap, f"[{path.name}] {chunk}"))

    scored.sort(key=lambda item: item[0], reverse=True)
    return [snippet for _, snippet in scored[:max_snippets]]
