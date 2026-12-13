"""Builds the message list sent to the LLM: system prompt, history, optional
math-verification and RAG notes, then the student's current message.
"""

import logging
import re

from equation_extraction import extract_equations
from knowledge_retriever import retrieve_relevant_notes
from math_verifier import equations_equivalent, expressions_equivalent
from schemas import ChatRequest
from settings import RAG_MAX_SNIPPETS, SYSTEM_PROMPT

logger = logging.getLogger("mathemus.tutor")

# Each check costs SymPy time, so only a few equations are checked per request.
_MAX_EQUATIONS_CHECKED = 3

# e.g. "I got 3x + 2", "it becomes x - 4", "simplified to 6x - 2"
_SIMPLIFICATION_RE = re.compile(
    r"(?:got|becomes?|simplif(?:y|ied)\s+to)\s+([A-Za-z0-9_().+\-*/^\s]+)",
    flags=re.IGNORECASE,
)


# --- Math verification -----------------------------------------------------

def _check_equation_step(req: ChatRequest) -> str | None:
    """Flag a new equation that isn't equivalent to the first equation in the history."""
    current_eqs = extract_equations(req.message)[:_MAX_EQUATIONS_CHECKED]
    prior_eqs = [eq for item in req.history for eq in extract_equations(item.content)]
    if not current_eqs or not prior_eqs:
        return None

    base_eq = prior_eqs[0]
    for candidate_eq in current_eqs:
        if candidate_eq == base_eq:
            continue
        if equations_equivalent(base_eq, candidate_eq) is False:
            return (
                f'Math check: "{candidate_eq}" is NOT equivalent to "{base_eq}". '
                "Do not call this step valid or logical; ask one focused guiding "
                "question to help the student spot what changed unevenly."
            )
    return None


def _check_expression_step(req: ChatRequest) -> str | None:
    """Flag a 'got <expr>' simplification that doesn't match a prior left-hand side."""
    match = _SIMPLIFICATION_RE.search(req.message)
    if not match or "=" in req.message:
        return None

    candidate_expr = match.group(1).strip().rstrip(".?!")
    checked = 0
    for item in reversed(req.history):
        for prior_eq in extract_equations(item.content):
            checked += 1
            if checked > _MAX_EQUATIONS_CHECKED:
                return None
            lhs = prior_eq.split("=", 1)[0].strip()
            if expressions_equivalent(lhs, candidate_expr) is False:
                return (
                    f'Math check: "{candidate_expr}" is NOT equivalent to "{lhs}". '
                    "Do not validate it; ask a focused guiding question so the "
                    "student checks the algebraic step."
                )
    return None


def build_verification_note(req: ChatRequest) -> str | None:
    return _check_equation_step(req) or _check_expression_step(req)


# --- Retrieval (RAG) -------------------------------------------------------

def build_rag_note(req: ChatRequest) -> str | None:
    recent_user_msgs = [m.content for m in req.history if m.role == "user"][-1:]
    combined_query = " ".join(recent_user_msgs + [req.message])

    snippets = retrieve_relevant_notes(combined_query, max_snippets=RAG_MAX_SNIPPETS)
    if not snippets:
        return None

    joined = "\n".join(f"- {s}" for s in snippets)
    return (
        "Reference context from local knowledge notes (use only if helpful; "
        "still ask one short Socratic question and never give the final answer):\n"
        f"{joined}"
    )


# --- Message assembly ------------------------------------------------------

def build_ollama_messages(req: ChatRequest) -> list[dict[str, str]]:
    """Order matters: system prompt, history, verification note, RAG note, user message."""
    messages: list[dict[str, str]] = [{"role": "system", "content": SYSTEM_PROMPT}]
    messages.extend({"role": m.role, "content": m.content} for m in req.history)

    verification_note = build_verification_note(req)
    if verification_note:
        messages.append({"role": "system", "content": verification_note})
        logger.info("math_verifier_flag triggered=not_equivalent")

    rag_note = build_rag_note(req)
    if rag_note:
        messages.append({"role": "system", "content": rag_note})
        logger.info("rag_context_attached snippets_included=true")

    messages.append({"role": "user", "content": req.message})
    return messages