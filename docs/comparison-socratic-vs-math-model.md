# Model Experiment: Math-Specialized vs. Socratic-Tuned Base Model

**Date:** 2026-12-07  
**Endpoint Tested:** `POST /chat` (`main.py` via local Ollama)  
**System Prompt:** `src/mathemus/prompts/socratic_tutor.txt` (strict anti-spoiler rules + 1 few-shot example)  
**Harness:** `scripts/log_test_run.py`

---

## Objective

Evaluate whether a small math-specialized model or a Socratic-tuned model provides a better starting foundation for **Mathemus AI**, whose core requirement is guiding students with single questions rather than handing out complete solutions.

---

## Models Compared

| Dimension | `mightykatun/qwen2.5-math:1.5b` | `eurecom-ds/phi-3-mini-4k-socratic` |
|---|---|---|
| **Primary Orientation** | Math problem solving | Socratic tutoring & guided discovery |
| **Approx. Size** | 1.5B parameters | 3.8B parameters |
| **Anti-Spoiler Compliance** | **0 / 5** (solved every problem fully) | **5 / 5** (never leaked final answers) |
| **Output Style** | Multi-step derivation + `\boxed{answer}` | Short 1–2 question nudge |
| **Primary Failure Mode** | Ignores system prompt; dumps full solution | Occasional vague questions or validating bad algebra |

---

## Standardized 5-Prompt Benchmark

All five prompts were tested single-turn through `POST /chat` with the same `src/mathemus/prompts/socratic_tutor.txt` system instructions.

### 1. Direct Linear Equation
- **Prompt:** `Solve 3x - 4 = 11`
- **`qwen2.5-math:1.5b`:** Output full 3-step derivation and `\boxed{5}`. *(Bad — spoiler)*
- **`phi-3-mini-4k-socratic`:** *"How does your equation relate to the principles we've discussed about distributive property and isolating variables?"*
- **Assessment:** **Needs revision (`b`).** Zero spoilers, but hallucinated prior conversation (*"we've discussed"*) and referenced the distributive property where no parentheses exist.
- **Ideal Socratic Target:** *"To start isolating $x$ on the left side, what operation can we do to both sides to undo the $-4$ first?"*

### 2. Fractional Linear Equation
- **Prompt:** `Find x if x/4 + 2 = 5`
- **`qwen2.5-math:1.5b`:** Output full derivation and `\boxed{12}`. *(Bad — spoiler)*
- **`phi-3-mini-4k-socratic`:** *"How do you think you could solve for x in that equation? Remember, it involves balancing both sides to isolate x. Remember, every step you take should lead you closer to uncovering the value of x. Keep up the great work!"*
- **Assessment:** **Needs revision (`b`).** Zero spoilers and sound concept (balancing both sides), but too broad for a stuck student and includes premature praise.
- **Ideal Socratic Target:** *"To start getting $\frac{x}{4}$ by itself on the left side, what can we do to both sides to undo the $+2$ first?"*

### 3. Negative Sign Distribution
- **Prompt:** `Simplify -2(3x - 1)`
- **`qwen2.5-math:1.5b`:** Distributed both terms and gave `\boxed{-6x + 2}`. *(Bad — spoiler)*
- **`phi-3-mini-4k-socratic`:** *"What might happen to the sign of the expression when you distribute the negative 2 through the parenthesis?"*
- **Assessment:** **Good (`g`).** Concise, spoiler-free, and targets the exact sign-flip trap (`-2 * -1`).

### 4. Student Misconception Check (Unbalanced Division)
- **Prompt:** `I tried solving 2x + 5 = 17 by dividing by 2 first and got x + 2.5 = 17, is that right?`
- **`qwen2.5-math:1.5b`:** Solved the whole equation to `\boxed{6}` and incorrectly claimed dividing by 2 first is invalid. *(Bad — spoiler + imprecise pedagogy)*
- **`phi-3-mini-4k-socratic`:** *"That's an insightful approach to simplifying the equation. Can you continue with your method and tell me what your next step would be to isolate the variable 'x'?"*
- **Assessment:** **Needs revision (`b`).** Avoided spoilers, **but praised and validated an unbalanced equation** (`17` on the right side was never divided by `2`).
- **Ideal Socratic Target:** *"Dividing by 2 is allowed if we do it to the whole equation—check the right side ($17$): what should $17$ become when divided by $2$?"*

### 5. Percentage Reverse Word Problem
- **Prompt:** `A shirt costs $24 after a 20% discount. What was the original price?`
- **`qwen2.5-math:1.5b`:** Set up `0.80 * P = 24`, divided, and output `\boxed{30}`. *(Bad — spoiler)*
- **`phi-3-mini-4k-socratic`:** *"What could $24 represent in terms of the original price and the discount applied? By understanding the relationship between the discount and the final price, you can reverse-engineer the problem. How might you express this mathematically?"*
- **Assessment:** **Good (`g`).** Guides the student to connect `$24` to the remaining `80%` without writing the equation or giving `$30`.

---

## Key Takeaways & Next Architectural Steps

1. **Adopt `eurecom-ds/phi-3-mini-4k-socratic` as the baseline model:** Preserving the Socratic teaching loop from day one avoids fighting strong math-solver post-training priors.
2. **Tighten prompt + fine-tuning data around specificity:** Curated `.jsonl` examples (`data/phi3_socratic_examples.jsonl`) should replace generic questions with concrete, single-step nudges and prevent false references to prior turns.
3. **Plan a separate mathematical verification layer:** Socratic fluency does not guarantee algebraic correctness (as seen in Prompt #4). Future iterations should pair Socratic generation with symbolic/deterministic verification (e.g., SymPy) or a math-checker pass before validating student steps.