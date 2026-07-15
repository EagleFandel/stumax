from src.k12_planner import build_all_plans, build_plan, build_tasks, find_learning_plan


def test_find_learning_plan_returns_prerequisite_chain():
    # chemistry_xzxbx3_rjb_cpt167 = 醇的消去反应
    # expected chain: 羟基 -> 醇 -> 醇的消去反应
    plan = find_learning_plan("chemistry_xzxbx3_rjb_cpt167", max_depth=3)
    assert plan["target"]["id"] == "chemistry_xzxbx3_rjb_cpt167"
    ids = [s["id"] for s in plan["steps"]]
    assert "chemistry_xzxbx3_rjb_cpt21" in ids  # 醇
    assert "chemistry_bx2_rjb_cpt204" in ids  # 羟基
    # Basics should come first.
    assert plan["steps"][0]["depth"] <= plan["steps"][-1]["depth"]


def test_find_learning_plan_stops_at_verified_concepts():
    state = {
        "chemistry_bx2_rjb_cpt204": {"state": "mastered"},
    }
    plan = find_learning_plan("chemistry_xzxbx3_rjb_cpt167", max_depth=3, state=state)
    ids = {s["id"] for s in plan["steps"]}
    assert "chemistry_bx2_rjb_cpt204" not in ids
    assert "chemistry_xzxbx3_rjb_cpt21" in ids


def test_find_learning_plan_for_non_k12_subject_has_empty_steps():
    plan = find_learning_plan("chinese_reading_main_idea")
    assert plan["target"]["name"] == "chinese_reading_main_idea"
    assert plan["steps"] == []


def test_build_tasks_creates_p0_for_blocking_state():
    state = {
        "chemistry_xzxbx3_rjb_cpt189": {
            "state": "needs_foundation",
            "name": "羰基",
            "evidence": [{"event_id": "e1", "action": "not_understood", "at": "2026-07-15T00:00:00Z"}],
        }
    }
    tasks = build_tasks(state)
    assert len(tasks) == 1
    assert tasks[0]["priority"] == "P0"
    assert tasks[0]["concept_id"] == "chemistry_xzxbx3_rjb_cpt189"
    assert "羰基" in tasks[0]["concept_name"]
    assert tasks[0]["deliverable"]
    assert tasks[0]["subject"] == "chemistry"
    assert "method" in tasks[0]
    assert "method_tip" in tasks[0]


def test_build_tasks_creates_p1_prerequisites():
    state = {
        "chemistry_xzxbx3_rjb_cpt167": {
            "state": "needs_foundation",
            "name": "醇的消去反应",
            "evidence": [{"event_id": "e1", "action": "not_understood", "at": "2026-07-15T00:00:00Z"}],
        }
    }
    tasks = build_tasks(state)
    priorities = [t["priority"] for t in tasks]
    assert "P0" in priorities
    assert "P1" in priorities
    # P0 should come before P1.
    assert priorities.index("P0") < priorities.index("P1")


def test_build_tasks_limits_total_tasks():
    # Many blocking concepts; only top ones should become tasks.
    state = {
        f"chemistry_xzxbx3_rjb_cpt{i}": {
            "state": "needs_foundation",
            "name": f"concept{i}",
            "evidence": [{"event_id": f"e{i}", "action": "not_understood", "at": f"2026-07-15T00:0{i}:00Z"}],
        }
        for i in range(1, 10)
    }
    tasks = build_tasks(state)
    assert len(tasks) <= 5


def test_build_tasks_respects_verified_stop():
    state = {
        "chemistry_bx2_rjb_cpt204": {"state": "mastered"},
        "chemistry_xzxbx3_rjb_cpt167": {
            "state": "needs_foundation",
            "name": "醇的消去反应",
            "evidence": [{"event_id": "e1", "action": "not_understood", "at": "2026-07-15T00:00:00Z"}],
        },
    }
    tasks = build_tasks(state)
    ids = {t["concept_id"] for t in tasks}
    assert "chemistry_bx2_rjb_cpt204" not in ids


def test_build_tasks_filters_by_subject():
    state = {
        "chemistry_xzxbx3_rjb_cpt189": {
            "state": "needs_foundation",
            "evidence": [{"event_id": "e1", "action": "not_understood", "at": "2026-07-15T00:00:00Z"}],
        },
        "math_9a_rjb_cpt16": {
            "state": "needs_foundation",
            "evidence": [{"event_id": "e2", "action": "not_understood", "at": "2026-07-15T00:00:00Z"}],
        },
    }
    chemistry_tasks = build_tasks(state, subject="chemistry")
    math_tasks = build_tasks(state, subject="math")
    assert all(t["subject"] == "chemistry" for t in chemistry_tasks)
    assert all(t["subject"] == "math" for t in math_tasks)


def test_build_tasks_for_non_k12_subject_has_no_p1():
    state = {
        "chinese_reading_main_idea": {
            "state": "needs_foundation",
            "evidence": [{"event_id": "e1", "action": "not_understood", "at": "2026-07-15T00:00:00Z"}],
        },
        "chinese_reading_key_details": {
            "state": "learning",
            "evidence": [{"event_id": "e2", "action": "need_example", "at": "2026-07-15T00:00:00Z"}],
        },
    }
    tasks = build_tasks(state, subject="chinese")
    priorities = [t["priority"] for t in tasks]
    assert "P0" in priorities
    assert "P2" in priorities
    assert "P1" not in priorities


def test_build_plan_structure():
    state = {
        "chemistry_xzxbx3_rjb_cpt189": {
            "state": "needs_foundation",
            "name": "羰基",
            "evidence": [{"event_id": "e1", "action": "not_understood", "at": "2026-07-15T00:00:00Z"}],
        }
    }
    plan = build_plan(state)
    assert plan["schema_version"] == 2
    assert "generated_at" in plan
    assert plan["subject"] == "all"
    assert plan["focus_concepts"] == ["chemistry_xzxbx3_rjb_cpt189"]
    assert len(plan["tasks"]) >= 1
    for task in plan["tasks"]:
        assert task["deliverable"]
        assert task["subject"] == "chemistry"


def test_build_plan_for_subject():
    state = {
        "math_9a_rjb_cpt16": {
            "state": "needs_foundation",
            "evidence": [{"event_id": "e1", "action": "not_understood", "at": "2026-07-15T00:00:00Z"}],
        }
    }
    plan = build_plan(state, subject="math")
    assert plan["subject"] == "math"
    assert all(t["subject"] == "math" for t in plan["tasks"])


def test_build_all_plans_groups_by_subject():
    state = {
        "chemistry_xzxbx3_rjb_cpt189": {
            "state": "needs_foundation",
            "evidence": [{"event_id": "e1", "action": "not_understood", "at": "2026-07-15T00:00:00Z"}],
        },
        "math_9a_rjb_cpt16": {
            "state": "needs_foundation",
            "evidence": [{"event_id": "e2", "action": "not_understood", "at": "2026-07-15T00:00:00Z"}],
        },
        "chinese_reading_main_idea": {
            "state": "needs_foundation",
            "evidence": [{"event_id": "e3", "action": "not_understood", "at": "2026-07-15T00:00:00Z"}],
        },
    }
    plans = build_all_plans(state)
    assert "chemistry" in plans
    assert "math" in plans
    assert "chinese" in plans
    assert "all" in plans
    assert all(t["subject"] == "chemistry" for t in plans["chemistry"]["tasks"])
    assert all(t["subject"] == "math" for t in plans["math"]["tasks"])
    assert all(t["subject"] == "chinese" for t in plans["chinese"]["tasks"])
    assert len(plans["all"]["tasks"]) == (
        len(plans["chemistry"]["tasks"]) +
        len(plans["math"]["tasks"]) +
        len(plans["chinese"]["tasks"])
    )
