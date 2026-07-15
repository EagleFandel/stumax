from src.k12_planner import build_plan, build_tasks, find_learning_plan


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


def test_build_plan_structure():
    state = {
        "chemistry_xzxbx3_rjb_cpt189": {
            "state": "needs_foundation",
            "name": "羰基",
            "evidence": [{"event_id": "e1", "action": "not_understood", "at": "2026-07-15T00:00:00Z"}],
        }
    }
    plan = build_plan(state)
    assert plan["schema_version"] == 1
    assert "generated_at" in plan
    assert plan["focus_concepts"] == ["chemistry_xzxbx3_rjb_cpt189"]
    assert len(plan["tasks"]) >= 1
    for task in plan["tasks"]:
        assert task["deliverable"]
