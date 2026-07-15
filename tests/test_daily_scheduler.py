from __future__ import annotations

import pytest

from src.daily_scheduler import build_schedule


@pytest.fixture
def sample_plan():
    return {
        "tasks": [
            {
                "id": "math-p0-1", "priority": "P0", "subject": "math",
                "concept_id": "c1", "concept_name": "函数单调性",
                "action": "relearn", "deliverable": "重做例题",
                "method": "math_five_step", "method_tip": "五步流程",
            },
            {
                "id": "physics-p1-1", "priority": "P1", "subject": "physics",
                "concept_id": "c2", "concept_name": "牛顿第二定律",
                "action": "prereq", "deliverable": "补前置知识",
                "method": "math_five_step", "method_tip": "拆题干",
            },
            {
                "id": "chem-p2-1", "priority": "P2", "subject": "chemistry",
                "concept_id": "c3", "concept_name": "氧化还原",
                "action": "learn", "deliverable": "看讲解",
                "method": "two_x_rule", "method_tip": "2X",
            },
            {
                "id": "bio-r0-1", "priority": "R0", "subject": "biology",
                "concept_id": "c4", "concept_name": "细胞呼吸",
                "action": "review", "deliverable": "复习",
                "method": "copy_card_error_book", "method_tip": "抄卡片",
            },
        ]
    }


def test_build_schedule_orders_by_priority(sample_plan):
    schedule = build_schedule(sample_plan, start_time="19:00", end_time="22:50")
    priorities = [b["priority"] for b in schedule["time_blocks"]]
    assert priorities == ["P0", "P1", "P2", "R0"]


def test_build_schedule_time_blocks_and_breaks(sample_plan):
    schedule = build_schedule(sample_plan, start_time="19:00", end_time="22:00")
    blocks = schedule["time_blocks"]
    assert blocks[0]["start"] == "19:00"
    assert blocks[0]["end"] == "19:50"
    # second block starts after 10-min break
    assert blocks[1]["start"] == "20:00"
    assert blocks[1]["end"] == "20:50"


def test_build_schedule_truncate_when_time_runs_out(sample_plan):
    schedule = build_schedule(sample_plan, start_time="19:00", end_time="20:30")
    assert len(schedule["time_blocks"]) == 1
    assert len(schedule["unscheduled"]) == 3


def test_build_schedule_method_metadata(sample_plan):
    schedule = build_schedule(sample_plan)
    block = schedule["time_blocks"][0]
    assert block["method"] == "math_five_step"
    assert block["method_name"] == "五步做题思路"
    assert block["method_tip"] == "五步流程"
