from __future__ import annotations

from datetime import date, datetime, timedelta, timezone

import pytest

from src.error_notebook import (
    REVIEW_INTERVALS,
    get_due_reviews,
    record_review_outcome,
    summarize,
)


def _days_from_now(days: int) -> str:
    return (datetime.now(timezone.utc) + timedelta(days=days)).isoformat()


def _days_ago(days: int) -> str:
    return (datetime.now(timezone.utc) - timedelta(days=days)).isoformat()


def make_queue(level: int = 1, next_days: int = 0) -> dict:
    return {
        "c1": {
            "level": level,
            "added_at": _days_ago(1),
            "next_review_at": _days_from_now(next_days),
            "source_events": ["e1"],
        }
    }


def test_get_due_reviews_includes_today_and_past():
    queue = make_queue(next_days=-1)
    due = get_due_reviews(queue)
    assert len(due) == 1
    assert due[0]["concept_id"] == "c1"


def test_get_due_reviews_excludes_future():
    queue = make_queue(next_days=3)
    due = get_due_reviews(queue)
    assert len(due) == 0


def test_record_pass_advances_level():
    queue = make_queue(level=1)
    record_review_outcome(queue, "c1", passed=True)
    assert queue["c1"]["level"] == 2


def test_record_pass_removes_after_final_level():
    queue = make_queue(level=len(REVIEW_INTERVALS))
    result = record_review_outcome(queue, "c1", passed=True)
    assert result["removed"] is True
    assert "c1" not in queue


def test_record_fail_resets_level():
    queue = make_queue(level=3)
    record_review_outcome(queue, "c1", passed=False)
    assert queue["c1"]["level"] == 1


def test_summarize_counts():
    queue = {
        "c1": {"level": 1, "next_review_at": _days_from_now(-1), "source_events": []},
        "c2": {"level": 2, "next_review_at": _days_from_now(3), "source_events": []},
    }
    summary = summarize(queue)
    assert summary["total"] == 2
    assert summary["due_today"] == 1
    assert summary["upcoming"] == 1
    assert summary["items"][0]["concept_id"] == "c1"
