from __future__ import annotations

import argparse
import json
import sys
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from src.k12_planner import build_all_plans, write_plan, write_subject_plan

INBOX_DIR = ROOT / "data" / "inbox" / "learning-feedback"
OUTPUT_STATE = ROOT / "data" / "learning-state.json"

# Action -> priority for determining state when multiple actions exist
ACTION_PRIORITY = {
    "not_understood": 5,
    "self_check_failed": 4,
    "need_example": 3,
    "understood": 2,
    "self_check_passed": 1,
}

# Ebbinghaus-like review intervals in days for error-queue items.
REVIEW_INTERVALS = [1, 2, 4, 7, 15, 30]


def load_batches(inbox_dir: Path):
    batches = []
    for path in sorted(inbox_dir.glob("*.json")):
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
            data["_source"] = path.name
            batches.append(data)
        except Exception as exc:
            print(f"[warn] failed to load {path}: {exc}")
    return batches


def merge_events(batches: list):
    """Deduplicate by event_id; later batches win."""
    events = {}
    for batch in batches:
        for event in batch.get("events", []):
            eid = event.get("event_id")
            if eid:
                events[eid] = event
    return list(events.values())


def _parse_at(value):
    """Parse ISO timestamp string to datetime; fall back to current time."""
    if not value:
        return datetime.now(timezone.utc)
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00"))
    except Exception:
        return datetime.now(timezone.utc)


def compute_mastery(events: list):
    """Compute per-concept state from events."""
    concepts = defaultdict(lambda: {
        "state": "unknown",
        "evidence": [],
        "self_check_passed_ids": set(),
        "last_at": None,
    })

    for event in sorted(events, key=lambda e: e.get("at", "")):
        action = event.get("action")
        at = event.get("at")
        for cid in event.get("concept_ids", []):
            entry = concepts[cid]
            entry["evidence"].append({
                "event_id": event.get("event_id"),
                "action": action,
                "step_id": event.get("step_id"),
                "question_id": event.get("question_id"),
                "at": at,
            })
            if at and (entry["last_at"] is None or at > entry["last_at"]):
                entry["last_at"] = at

            if action == "not_understood":
                entry["state"] = "needs_foundation"
            elif action == "self_check_failed":
                if entry["state"] in ("mastered", "verified_once"):
                    entry["state"] = "learning"
                else:
                    entry["state"] = "needs_foundation"
            elif action == "need_example":
                if entry["state"] not in ("needs_foundation",):
                    entry["state"] = "learning"
            elif action == "understood":
                if entry["state"] not in ("verified_once", "mastered"):
                    entry["state"] = "self_reported_understood"
            elif action == "self_check_passed":
                eid = event.get("event_id")
                if eid:
                    entry["self_check_passed_ids"].add(eid)
                passed_count = len(entry["self_check_passed_ids"])
                if passed_count >= 2:
                    entry["state"] = "mastered"
                else:
                    entry["state"] = "verified_once"

    result = {}
    for cid, data in concepts.items():
        result[cid] = {
            "state": data["state"],
            "evidence": data["evidence"],
            "self_check_passed_count": len(data["self_check_passed_ids"]),
            "last_at": data["last_at"],
        }
    return result


def compute_error_queue(events: list) -> dict:
    """Build a spaced-repetition error queue from need_error_review and self_check events.

    Items progress through levels 1..6 using REVIEW_INTERVALS. A self_check_failed
    resets the level to 1; passing level 6 removes the item from the queue.
    """
    queue = {}

    for event in sorted(events, key=lambda e: e.get("at", "")):
        action = event.get("action")
        at = _parse_at(event.get("at"))
        for cid in event.get("concept_ids", []):
            if action == "need_error_review":
                if cid not in queue:
                    queue[cid] = {
                        "level": 1,
                        "added_at": event.get("at") or at.isoformat(),
                        "next_review_at": (at + timedelta(days=REVIEW_INTERVALS[0])).isoformat(),
                        "source_events": [event.get("event_id")],
                    }
                else:
                    eid = event.get("event_id")
                    if eid and eid not in queue[cid]["source_events"]:
                        queue[cid]["source_events"].append(eid)
            elif action == "self_check_passed" and cid in queue:
                level = queue[cid]["level"] + 1
                if level > len(REVIEW_INTERVALS):
                    del queue[cid]
                else:
                    queue[cid]["level"] = level
                    queue[cid]["next_review_at"] = (at + timedelta(days=REVIEW_INTERVALS[level - 1])).isoformat()
            elif action == "self_check_failed" and cid in queue:
                queue[cid]["level"] = 1
                queue[cid]["next_review_at"] = (at + timedelta(days=REVIEW_INTERVALS[0])).isoformat()

    return queue


def write_learning_state(state: dict, error_queue: dict | None = None):
    now = datetime.now(timezone.utc).isoformat()
    enriched = {}
    for cid, data in state.items():
        enriched[cid] = {
            **data,
            "name": cid,
        }
    payload = {
        "schema_version": 2,
        "generated_at": now,
        "concepts": enriched,
    }
    if error_queue is not None:
        payload["error_queue"] = error_queue
    OUTPUT_STATE.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_STATE.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")


def generate_plans(state: dict, error_queue: dict | None = None) -> dict[str, dict]:
    """Generate per-subject plans plus aggregate plan from mastery state."""
    return build_all_plans(state, error_queue=error_queue)


def write_plans(plans: dict[str, dict]):
    for subject, plan in plans.items():
        if subject == "all":
            write_plan(plan)
        else:
            write_subject_plan(subject, plan)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--inbox", type=Path, default=INBOX_DIR)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    batches = load_batches(args.inbox)
    events = merge_events(batches)
    state = compute_mastery(events)
    error_queue = compute_error_queue(events)

    if args.dry_run:
        print(json.dumps({"concepts": state, "error_queue": error_queue}, ensure_ascii=False, indent=2))
        return

    write_learning_state(state, error_queue)
    plans = generate_plans(state, error_queue=error_queue)
    write_plans(plans)

    print(f"INGESTed {len(events)} events across {len(state)} concepts.")
    print(f"Error queue: {len(error_queue)} item(s).")
    print(f"Generated plans for {len(plans) - 1} subject(s), {len(plans['all']['tasks'])} total tasks.")
    print(f"Updated: {OUTPUT_STATE}")


if __name__ == "__main__":
    main()
