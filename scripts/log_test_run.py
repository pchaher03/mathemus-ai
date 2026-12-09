from datetime import datetime, timezone
import json
from pathlib import Path
import httpx

API_URL = "http://127.0.0.1:8000/chat"
OUTPUT_PATH = Path(__file__).resolve().parent.parent / "data" / "phi3_socratic_examples.jsonl"


def send_chat_message(message: str, history: list[dict[str, str]] | None = None) -> str:
    payload: dict = {"message": message}
    if history:
        payload["history"] = history

    with httpx.Client(timeout=120) as client:
        response = client.post(API_URL, json=payload)
        response.raise_for_status()
        data = response.json()
        return data["reply"]


def append_jsonl(path: Path, record: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")


def prompt_and_save_turn(
    current_message: str,
    history: list[dict[str, str]],
    turn_number: int,
) -> tuple[bool, str | None]:
    """Send one turn, prompt to save, and return (saved, reply).

    Returns (False, None) if skipped or if the request fails.
    """
    try:
        reply = send_chat_message(current_message, history=history)
    except httpx.HTTPError as exc:
        print(f"\n[Error] Request failed: {exc}\n")
        return False, None

    print(f"\n--- Model Reply (Turn {turn_number}) ---")
    print(reply)
    print("------------------------------------\n")

    choice = input("Save this run? [g]ood / [b]ad (needs ideal reply) / [s]kip: ").strip().lower()

    if choice in ("s", "skip"):
        print("Skipped.\n")
        return False, None

    record: dict = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "turn": turn_number,
        "history": list(history),
        "prompt": current_message,
    }

    if choice in ("b", "bad"):
        ideal_reply = input("Enter ideal Socratic reply: ").strip()
        record["status"] = "needs_revision"
        record["bad_reply"] = reply
        record["ideal_reply"] = ideal_reply
    else:
        note = input("Optional note (or press Enter): ").strip()
        record["status"] = "good"
        record["reply"] = reply
        if note:
            record["note"] = note

    append_jsonl(OUTPUT_PATH, record)
    print(f"Saved to {OUTPUT_PATH}\n")
    return True, reply


def main() -> None:
    print(f"Sending test prompts to {API_URL}")
    print(f"Logging examples to {OUTPUT_PATH}")
    print("Press Enter on an empty prompt to quit.\n")

    while True:
        first_prompt = input("Student prompt: ").strip()
        if not first_prompt:
            print("Done logging.")
            break

        history: list[dict[str, str]] = []
        turn = 1

        saved, reply = prompt_and_save_turn(first_prompt, history, turn)
        if not saved or reply is None:
            continue

        # The student message that produced `reply`; goes into history next turn.
        last_prompt = first_prompt

        while True:
            cont = input("Continue conversation? [y/N]: ").strip().lower()
            if cont not in ("y", "yes"):
                print("Starting a new topic.\n")
                break

            history.append({"role": "user", "content": last_prompt})
            history.append({"role": "assistant", "content": reply})
            turn += 1

            next_prompt = input(f"Student reply (turn {turn}, or Enter to stop): ").strip()
            if not next_prompt:
                print("Ending conversation.\n")
                break

            saved, next_reply = prompt_and_save_turn(next_prompt, history, turn)
            if not saved or next_reply is None:
                print("Ending conversation due to skip/error.\n")
                break

            last_prompt = next_prompt
            reply = next_reply


if __name__ == "__main__":
    main()