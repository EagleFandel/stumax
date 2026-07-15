from __future__ import annotations

import argparse
import json
import sys
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from src.k12_planner import load_error_queue, load_state

STATE_PATH = ROOT / "data" / "learning-state.json"
REVIEW_INTERVALS = [1, 2, 4, 7, 15, 30]


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def get_due_reviews(queue: dict, on: date | None = None) -> list[dict]:
    """Return queue items whose next_review_at is on or before the given date."""
    on = on or datetime.now(timezone.utc).date()
    due = []
    for cid, info in queue.items():
        next_at = datetime.fromisoformat(info["next_review_at"])
        # Normalize to date; timezone-aware comparison
        if next_at.date() <= on:
            due.append({"concept_id": cid, **info})
    return sorted(due, key=lambda x: x["next_review_at"])


def record_review_outcome(
    queue: dict,
    concept_id: str,
    passed: bool,
    at: datetime | None = None,
) -> dict:
    """Advance or reset an error-queue item based on review outcome."""
    if concept_id not in queue:
        raise KeyError(f"Concept {concept_id} is not in the error queue")
    at = at or datetime.now(timezone.utc)
    item = queue[concept_id]
    if passed:
        level = item.get("level", 1) + 1
        if level > len(REVIEW_INTERVALS):
            del queue[concept_id]
            return {"removed": True, "concept_id": concept_id}
        item["level"] = level
        item["next_review_at"] = (at + timedelta(days=REVIEW_INTERVALS[level - 1])).isoformat()
    else:
        item["level"] = 1
        item["next_review_at"] = (at + timedelta(days=REVIEW_INTERVALS[0])).isoformat()
    item["last_reviewed_at"] = at.isoformat()
    return {"removed": False, "concept_id": concept_id, "level": item["level"]}


def save_error_queue(queue: dict, state_path: Path = STATE_PATH):
    """Persist the error queue back into learning-state.json."""
    data = load_state(state_path)
    data["error_queue"] = queue
    state_path.parent.mkdir(parents=True, exist_ok=True)
    state_path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def summarize(queue: dict) -> dict:
    """Summary stats for the error queue."""
    today = datetime.now(timezone.utc).date()
    due_today = get_due_reviews(queue, today)
    upcoming = [
        {"concept_id": cid, **info}
        for cid, info in queue.items()
        if datetime.fromisoformat(info["next_review_at"]).date() > today
    ]
    return {
        "total": len(queue),
        "due_today": len(due_today),
        "upcoming": len(upcoming),
        "items": sorted(
            [{"concept_id": cid, **info} for cid, info in queue.items()],
            key=lambda x: x["next_review_at"],
        ),
    }


def main():
    parser = argparse.ArgumentParser(description="Error notebook / forgetting-curve review tracker")
    subparsers = parser.add_subparsers(dest="command", required=True)

    subparsers.add_parser("list", help="List all error-queue items")

    due = subparsers.add_parser("due", help="List reviews due today or on a specific date")
    due.add_argument("--date", type=date.fromisoformat, help="ISO date (YYYY-MM-DD); defaults to today")

    pass_cmd = subparsers.add_parser("pass", help="Record a passed review for a concept")
    pass_cmd.add_argument("concept_id", help="Concept ID")

    fail_cmd = subparsers.add_parser("fail", help="Record a failed review for a concept")
    fail_cmd.add_argument("concept_id", help="Concept ID")

    reset = subparsers.add_parser("reset", help="Reset an item to level 1")
    reset.add_argument("concept_id", help="Concept ID")

    args = parser.parse_args()

    queue = load_error_queue(STATE_PATH)

    if args.command == "list":
        summary = summarize(queue)
        print(json.dumps(summary, ensure_ascii=False, indent=2))
    elif args.command == "due":
        on = args.date or datetime.now(timezone.utc).date()
        items = get_due_reviews(queue, on)
        print(json.dumps({"date": on.isoformat(), "count": len(items), "items": items}, ensure_ascii=False, indent=2))
    elif args.command == "pass":
        result = record_review_outcome(queue, args.concept_id, passed=True)
        save_error_queue(queue, STATE_PATH)
        print(json.dumps(result, ensure_ascii=False, indent=2))
    elif args.command == "fail":
        result = record_review_outcome(queue, args.concept_id, passed=False)
        save_error_queue(queue, STATE_PATH)
        print(json.dumps(result, ensure_ascii=False, indent=2))
    elif args.command == "reset":
        if args.concept_id not in queue:
            print(f"Concept {args.concept_id} not in queue", file=sys.stderr)
            sys.exit(1)
        queue[args.concept_id]["level"] = 1
        queue[args.concept_id]["next_review_at"] = _now_iso()
        save_error_queue(queue, STATE_PATH)
        print(json.dumps({"concept_id": args.concept_id, "level": 1}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
