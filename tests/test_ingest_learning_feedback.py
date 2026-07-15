import json
from pathlib import Path

import pytest

from src.ingest_learning_feedback import compute_mastery, merge_events


def event(eid, action, concept_ids, at="2026-07-15T12:00:00+08:00"):
    return {
        "event_id": eid,
        "schema_version": 1,
        "lesson_id": "l1",
        "question_id": "q1",
        "step_id": "s1",
        "action": action,
        "concept_ids": concept_ids,
        "at": at,
    }


def test_merge_events_deduplicates_by_id():
    batches = [
        {"events": [event("a", "not_understood", ["c1"])]},
        {"events": [event("a", "understood", ["c1"])]},
    ]
    merged = merge_events(batches)
    assert len(merged) == 1
    assert merged[0]["action"] == "understood"


def test_not_understood_sets_needs_foundation():
    state = compute_mastery([event("a", "not_understood", ["c1"])])
    assert state["c1"]["state"] == "needs_foundation"


def test_self_check_passed_twice_becomes_mastered():
    state = compute_mastery([
        event("a", "self_check_passed", ["c1"], "2026-07-15T10:00:00+08:00"),
        event("b", "self_check_passed", ["c1"], "2026-07-15T11:00:00+08:00"),
    ])
    assert state["c1"]["state"] == "mastered"


def test_not_understood_after_mastered_resets():
    state = compute_mastery([
        event("a", "self_check_passed", ["c1"], "2026-07-15T10:00:00+08:00"),
        event("b", "self_check_passed", ["c1"], "2026-07-15T11:00:00+08:00"),
        event("c", "not_understood", ["c1"], "2026-07-15T12:00:00+08:00"),
    ])
    assert state["c1"]["state"] == "needs_foundation"
