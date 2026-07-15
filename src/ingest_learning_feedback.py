from __future__ import annotations

import argparse
import json
import sys
from collections import defaultdict
from datetime import datetime, timezone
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


def write_learning_state(state: dict):
    now = datetime.now(timezone.utc).isoformat()
    enriched = {}
    for cid, data in state.items():
        enriched[cid] = {
            **data,
            "name": cid,
        }
    payload = {
        "schema_version": 1,
        "generated_at": now,
        "concepts": enriched,
    }
    OUTPUT_STATE.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_STATE.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")


def generate_plans(state: dict) -> dict[str, dict]:
    """Generate per-subject plans plus aggregate plan from mastery state."""
    return build_all_plans(state)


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

    if args.dry_run:
        print(json.dumps(state, ensure_ascii=False, indent=2))
        return

    write_learning_state(state)
    plans = generate_plans(state)
    write_plans(plans)

    print(f"INGESTed {len(events)} events across {len(state)} concepts.")
    print(f"Generated plans for {len(plans) - 1} subject(s), {len(plans['all']['tasks'])} total tasks.")
    print(f"Updated: {OUTPUT_STATE}")


if __name__ == "__main__":
    main()
