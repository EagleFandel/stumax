from __future__ import annotations

import json
import uuid
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
INBOX_DIR = ROOT / "data" / "inbox" / "learning-feedback"


def main():
    """Seed a sample feedback batch for demonstration / testing.

    This creates the same file format that the bridge server would create,
    so running `python scripts/ingest_learning_feedback.py` afterwards
    produces a non-empty learning plan.
    """
    INBOX_DIR.mkdir(parents=True, exist_ok=True)

    now = datetime.now(timezone.utc)
    batch_id = str(uuid.uuid4())
    timestamp = now.strftime("%Y-%m-%dT%H%M%SZ")
    filename = f"sample-{timestamp}-chem-organic-synthesis-2026-07-12-q1-{batch_id}.json"

    events = [
        {
            "event_id": str(uuid.uuid4()),
            "schema_version": 1,
            "lesson_id": "chem-organic-synthesis-2026-07-12-q1",
            "question_id": "q1",
            "step_id": "identify-carbonyl",
            "action": "not_understood",
            "concept_ids": ["chemistry_xzxbx3_rjb_cpt189"],
            "at": now.isoformat(),
            "note": "对羰基和酮的区别不清楚",
        },
        {
            "event_id": str(uuid.uuid4()),
            "schema_version": 1,
            "lesson_id": "chem-organic-synthesis-2026-07-12-q1",
            "question_id": "q1",
            "step_id": "elimination-definition",
            "action": "self_check_failed",
            "concept_ids": ["chemistry_xzxbx3_rjb_cpt149", "chemistry_xzxbx3_rjb_cpt167"],
            "at": now.isoformat(),
            "note": "",
        },
    ]

    batch = {
        "batch_id": batch_id,
        "schema_version": 1,
        "lesson_id": "chem-organic-synthesis-2026-07-12-q1",
        "synced_at": now.isoformat(),
        "events": events,
        "accepted_event_ids": [e["event_id"] for e in events],
    }

    path = INBOX_DIR / filename
    path.write_text(json.dumps(batch, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Seeded {len(events)} events to {path}")
    print("Run: python scripts/lesson_board_cli.py sync")


if __name__ == "__main__":
    main()
