from __future__ import annotations

import argparse
import json
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from src.k12_kgraph_query import get_node, get_prerequisites

STATE_PATH = ROOT / "data" / "learning-state.json"
PLAN_JSON_PATH = ROOT / "data" / "learning-plan.json"

BLOCKING_STATES = {"needs_foundation", "self_check_failed"}
STOP_STATES = {"verified_once", "mastered"}
LEARNING_STATES = {"learning"}


def load_state(path: Path = STATE_PATH) -> dict:
    if not path.exists():
        return {}
    data = json.loads(path.read_text(encoding="utf-8"))
    return data.get("concepts", {})


def find_learning_plan(concept_id: str, max_depth: int = 3, state: dict | None = None) -> dict:
    state = state or {}
    target_node = get_node(concept_id)
    target_name = target_node.get("name", concept_id) if target_node else concept_id
    target_state = state.get(concept_id, {}).get("state", "unknown")

    stop_ids = {cid for cid, data in state.items() if data.get("state") in STOP_STATES}
    prereqs = get_prerequisites(concept_id, max_depth=max_depth, stop_ids=stop_ids)
    prereqs.sort(key=lambda x: (x["depth"], x["name"]))

    steps = []
    for p in prereqs:
        p_state = state.get(p["id"], {}).get("state", "unknown")
        steps.append({
            "id": p["id"],
            "name": p["name"],
            "state": p_state,
            "depth": p["depth"],
            "definition": p.get("definition", ""),
            "importance": p.get("importance", ""),
            "edge_evidence": p.get("edge_evidence", ""),
        })

    return {
        "target": {
            "id": concept_id,
            "name": target_name,
            "state": target_state,
        },
        "steps": steps,
        "already_known": sorted(stop_ids),
    }


def _make_deliverable(name: str, definition: str, is_target: bool) -> str:
    if is_target:
        return f"能独立运用『{name}』解决对应问题，并说明判断依据。"
    if definition:
        return f"能用自己的话解释『{name}』，并举例说明其含义。"
    return f"能判断一个情境是否涉及『{name}』，并说出关键特征。"


def build_tasks(state: dict, max_tasks: int = 5, max_focus: int = 3) -> list:
    tasks = []
    focus_ids = []
    used_ids = set()

    blocking = [
        (cid, data) for cid, data in state.items()
        if data.get("state") in BLOCKING_STATES
    ]
    blocking.sort(key=lambda x: (x[1].get("last_at") or "", x[0]), reverse=True)

    for cid, data in blocking[:max_focus]:
        node = get_node(cid)
        name = node.get("name", cid) if node else cid
        evidence_list = data.get("evidence", [])
        action = evidence_list[-1].get("action") if evidence_list else data.get("state")
        action_label = {
            "not_understood": "点击没看懂",
            "self_check_failed": "自检失败",
            "need_example": "请求例题",
        }.get(action, action or "状态为需补基础")
        tasks.append({
            "id": f"t{len(tasks) + 1}",
            "priority": "P0",
            "concept_id": cid,
            "concept_name": name,
            "action": "补基础",
            "evidence": f"状态 {data.get('state')}（{action_label}）",
            "deliverable": _make_deliverable(name, node.get("properties", {}).get("definition", "") if node else "", is_target=True),
        })
        focus_ids.append(cid)
        used_ids.add(cid)

    prerequisite_steps = []
    for focus_id in focus_ids:
        plan = find_learning_plan(focus_id, max_depth=3, state=state)
        for step in plan["steps"]:
            if step["id"] in used_ids:
                continue
            if step["state"] in STOP_STATES:
                continue
            used_ids.add(step["id"])
            prerequisite_steps.append(step)

    prerequisite_steps.sort(key=lambda x: (x["depth"], x["name"]))
    remaining = max_tasks - len(tasks)
    for step in prerequisite_steps[:remaining]:
        tasks.append({
            "id": f"t{len(tasks) + 1}",
            "priority": "P1",
            "concept_id": step["id"],
            "concept_name": step["name"],
            "action": "先修补漏",
            "evidence": f"{step['depth']} 层先修：{step.get('edge_evidence', '')}" if step.get("edge_evidence") else f"{step['depth']} 层先修",
            "deliverable": _make_deliverable(step["name"], step.get("definition", ""), is_target=False),
        })

    learning = [
        (cid, data) for cid, data in state.items()
        if data.get("state") in LEARNING_STATES and cid not in used_ids
    ]
    learning.sort(key=lambda x: (x[1].get("last_at") or "", x[0]), reverse=True)
    remaining = max_tasks - len(tasks)
    for cid, data in learning[:remaining]:
        node = get_node(cid)
        name = node.get("name", cid) if node else cid
        tasks.append({
            "id": f"t{len(tasks) + 1}",
            "priority": "P2",
            "concept_id": cid,
            "concept_name": name,
            "action": "继续学习",
            "evidence": "状态为学习中，需要持续投入",
            "deliverable": _make_deliverable(name, node.get("properties", {}).get("definition", "") if node else "", is_target=False),
        })

    return tasks


def build_plan(state: dict | None = None) -> dict:
    state = state if state is not None else load_state()
    tasks = build_tasks(state)
    focus_concepts = [t["concept_id"] for t in tasks if t["priority"] == "P0"]
    now = datetime.now(timezone.utc).isoformat()
    return {
        "schema_version": 1,
        "generated_at": now,
        "focus_concepts": focus_concepts,
        "tasks": tasks,
    }


def write_plan(plan: dict):
    PLAN_JSON_PATH.parent.mkdir(parents=True, exist_ok=True)
    PLAN_JSON_PATH.write_text(json.dumps(plan, ensure_ascii=False, indent=2), encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description="Build a chemistry learning plan from K12-KGraph + mastery state.")
    parser.add_argument("--state", type=Path, default=STATE_PATH, help="Path to learning-state.json")
    parser.add_argument("--dry-run", action="store_true", help="Print plan to stdout instead of writing files")
    args = parser.parse_args()

    state = load_state(args.state)
    plan = build_plan(state)

    if args.dry_run:
        print(json.dumps(plan, ensure_ascii=False, indent=2))
        return

    write_plan(plan)
    print(f"Generated {len(plan['tasks'])} tasks.")
    print(f"Updated: {PLAN_JSON_PATH}")


if __name__ == "__main__":
    main()
