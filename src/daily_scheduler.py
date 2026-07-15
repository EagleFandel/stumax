from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from src.k12_planner import build_all_plans, load_error_queue, load_state
from src.study_methods import get_method

PLAN_PATH = ROOT / "data" / "learning-plan.json"
STATE_PATH = ROOT / "data" / "learning-state.json"
SCHEDULE_PATH = ROOT / "data" / "daily-schedule.json"

PRIORITY_ORDER = {"P0": 0, "P1": 1, "P2": 2, "R0": 3}
DEFAULT_START = "19:00"
DEFAULT_END = "22:00"
BLOCK_MINUTES = 50
BREAK_MINUTES = 10


def _parse_time(value: str, base: datetime) -> datetime:
    """Parse HH:MM and combine with base date."""
    hour, minute = map(int, value.split(":", 1))
    return base.replace(hour=hour, minute=minute, second=0, microsecond=0)


def _format_time(dt: datetime) -> str:
    return dt.strftime("%H:%M")


def _sort_tasks(tasks: list) -> list:
    return sorted(tasks, key=lambda t: (PRIORITY_ORDER.get(t["priority"], 99), t["id"]))


def build_schedule(
    plan: dict,
    start_time: str = DEFAULT_START,
    end_time: str = DEFAULT_END,
    block_minutes: int = BLOCK_MINUTES,
    break_minutes: int = BREAK_MINUTES,
) -> dict:
    """Convert a learning plan into a time-blocked daily schedule."""
    now = datetime.now(timezone.utc)
    base = now.astimezone()
    start = _parse_time(start_time, base)
    end = _parse_time(end_time, base)
    if end <= start:
        end = end + timedelta(days=1)

    sorted_tasks = _sort_tasks(plan.get("tasks", []))
    time_blocks = []
    current = start

    for task in sorted_tasks:
        block_end = current + timedelta(minutes=block_minutes)
        if block_end > end:
            break
        method = get_method(task.get("method", ""))
        time_blocks.append({
            "start": _format_time(current),
            "end": _format_time(block_end),
            "task_id": task["id"],
            "priority": task["priority"],
            "subject": task["subject"],
            "concept_id": task["concept_id"],
            "concept_name": task["concept_name"],
            "action": task["action"],
            "method": task.get("method"),
            "method_name": method["name"] if method else None,
            "method_tip": task.get("method_tip"),
            "deliverable": task["deliverable"],
        })
        current = block_end + timedelta(minutes=break_minutes)

    unscheduled = sorted_tasks[len(time_blocks):]

    return {
        "schema_version": 1,
        "generated_at": now.isoformat(),
        "date": base.date().isoformat(),
        "start": start_time,
        "end": end_time,
        "block_minutes": block_minutes,
        "break_minutes": break_minutes,
        "time_blocks": time_blocks,
        "unscheduled": [
            {
                "task_id": t["id"],
                "priority": t["priority"],
                "subject": t["subject"],
                "concept_name": t["concept_name"],
                "action": t["action"],
            }
            for t in unscheduled
        ],
    }


def write_schedule(schedule: dict, path: Path = SCHEDULE_PATH):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(schedule, ensure_ascii=False, indent=2), encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description="Generate a time-blocked daily schedule from the learning plan.")
    parser.add_argument("--plan", type=Path, default=PLAN_PATH, help="Path to learning-plan.json")
    parser.add_argument("--state", type=Path, default=STATE_PATH, help="Path to learning-state.json")
    parser.add_argument("--start", default=DEFAULT_START, help="Start time HH:MM")
    parser.add_argument("--end", default=DEFAULT_END, help="End time HH:MM")
    parser.add_argument("--dry-run", action="store_true", help="Print schedule to stdout instead of writing")
    args = parser.parse_args()

    if args.plan.exists():
        plan = json.loads(args.plan.read_text(encoding="utf-8"))
    else:
        state = load_state(args.state)
        error_queue = load_error_queue(args.state)
        plan = build_all_plans(state, error_queue=error_queue)["all"]

    schedule = build_schedule(plan, start_time=args.start, end_time=args.end)

    if args.dry_run:
        print(json.dumps(schedule, ensure_ascii=False, indent=2))
        return

    write_schedule(schedule)
    print(f"Generated {len(schedule['time_blocks'])} time blocks.")
    print(f"Updated: {SCHEDULE_PATH}")


if __name__ == "__main__":
    main()
