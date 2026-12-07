from datetime import datetime, timezone
import json
from pathlib import Path
import httpx

API_URL = "http://127.0.0.1:8000/chat"
OUTPUT_PATH = Path(__file__).resolve().parent.parent / "data" / "phi3_socratic_examples.jsonl"

def send_chat_message(message: str) -> str:
    with httpx.Client(timeout=120) as client:
        response = client.post(API_URL, json={"message": message})
        response. raise_for_status()
        data = response.json()
        return data["reply"]


def append_jsonl(path: Path, record: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")


def main() -> None:
    print(f"Sending test prompts to {API_URL}")
    print(f"Logging examples to {OUTPUT_PATH}")
    print("Press Enter on an empty prompt to quit.\n")

    while True:
        prompt = input("Student prompt: ").strip()
        if not prompt:
            print("Done logging.")
            break

        try:
            reply = send_chat_message(prompt)
        except httpx.HTTPError as exc:
            print(f"\n[Error] Request failed: {exc}\n")
            continue

        print("\n--- Model Reply ---")
        print(reply)
        print("-------------------\n")

        choice = input("Save this run? [g]ood / [b]ad (needs ideal reply) / [s]kip: ").strip().lower()

        if choice in ("s", "skip"):
            print("Skipped.\n")
            continue

        record = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "prompt": prompt,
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


if __name__ == "__main__":
    main()