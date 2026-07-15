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
from src.k12_kgraph_query import ALL_SUBJECTS, K12_SUBJECTS, get_node, get_prerequisites
from src.study_methods import method_tip, suggest_method

STATE_PATH = ROOT / "data" / "learning-state.json"
PLAN_JSON_PATH = ROOT / "data" / "learning-plan.json"


BLOCKING_STATES = {"needs_foundation", "self_check_failed"}
STOP_STATES = {"verified_once", "mastered"}
LEARNING_STATES = {"learning"}


def _subject_from_id(concept_id: str) -> str | None:
    if not concept_id or "_" not in concept_id:
        return None
    prefix = concept_id.split("_", 1)[0]
    return prefix if prefix in ALL_SUBJECTS else None


def load_state(path: Path = STATE_PATH) -> dict:
    if not path.exists():
        return {}
    data = json.loads(path.read_text(encoding="utf-8"))
    return data.get("concepts", {})


def load_error_queue(path: Path = STATE_PATH) -> dict:
    if not path.exists():
        return {}
    data = json.loads(path.read_text(encoding="utf-8"))
    return data.get("error_queue", {})


def _filter_by_subject(state: dict, subject: str | None) -> list:
    if subject is None:
        return list(state.items())
    return [(cid, data) for cid, data in state.items() if _subject_from_id(cid) == subject]


def find_learning_plan(concept_id: str, subject: str | None = None, max_depth: int = 3, state: dict | None = None) -> dict:
    """Build a learning plan for a single concept.

    For K12 subjects this includes prerequisite chains. For non-K12 subjects
    (chinese/english/politics) the steps list is empty because we have no graph.
    """
    state = state or {}
    subj = subject or _subject_from_id(concept_id)
    target_node = get_node(concept_id, subject=subj) if subj in K12_SUBJECTS else None
    target_name = target_node.get("name", concept_id) if target_node else concept_id
    target_state = state.get(concept_id, {}).get("state", "unknown")

    steps = []
    if subj in K12_SUBJECTS:
        stop_ids = {cid for cid, data in state.items() if data.get("state") in STOP_STATES}
        prereqs = get_prerequisites(concept_id, subject=subj, max_depth=max_depth, stop_ids=stop_ids)
        prereqs.sort(key=lambda x: (x["depth"], x["name"]))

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
    }


def _make_deliverable(name: str, definition: str, is_target: bool) -> str:
    if is_target:
        return f"能独立运用『{name}』解决对应问题，并说明判断依据。"
    if definition:
        return f"能用自己的话解释『{name}』，并举例说明其含义。"
    return f"能判断一个情境是否涉及『{name}』，并说出关键特征。"


def _concept_name_and_definition(concept_id: str, subject: str | None) -> tuple[str, str]:
    node = get_node(concept_id, subject=subject) if subject in K12_SUBJECTS else None
    if node is None:
        return concept_id, ""
    props = node.get("properties", {})
    return node.get("name", concept_id), props.get("definition", "")


def _latest_action(evidence: list) -> str | None:
    if not evidence:
        return None
    return evidence[-1].get("action")


def build_tasks(state: dict, subject: str | None = None, error_queue: dict | None = None, max_tasks: int = 5, max_focus: int = 3, max_reviews: int = 2) -> list:
    """Generate prioritized tasks for one subject (or all subjects if subject is None)."""
    concepts = _filter_by_subject(state, subject)
    error_queue = error_queue or {}
    tasks = []
    focus_ids = []
    used_ids = set()

    blocking = [(cid, data) for cid, data in concepts if data.get("state") in BLOCKING_STATES]
    blocking.sort(key=lambda x: (x[1].get("last_at") or "", x[0]), reverse=True)

    for cid, data in blocking[:max_focus]:
        subj = subject or _subject_from_id(cid)
        name, definition = _concept_name_and_definition(cid, subj)
        evidence_list = data.get("evidence", [])
        action = evidence_list[-1].get("action") if evidence_list else data.get("state")
        action_label = {
            "not_understood": "点击没看懂",
            "self_check_failed": "自检失败",
            "need_example": "请求例题",
        }.get(action, action or "状态为需补基础")
        task = {
            "id": f"t{len(tasks) + 1}",
            "priority": "P0",
            "subject": subj,
            "concept_id": cid,
            "concept_name": name,
            "action": "补基础",
            "evidence": f"状态 {data.get('state')}（{action_label}）",
            "deliverable": _make_deliverable(name, definition, is_target=True),
        }
        method = suggest_method(subj, "P0", action=action)
        if method:
            task["method"] = method["id"]
            task["method_tip"] = method["description"]
        tasks.append(task)
        focus_ids.append(cid)
        used_ids.add(cid)

    prerequisite_steps = []
    if subject is None or subject in K12_SUBJECTS:
        for focus_id in focus_ids:
            subj = subject or _subject_from_id(focus_id)
            plan = find_learning_plan(focus_id, subject=subj, max_depth=3, state=state)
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
            subj = subject or _subject_from_id(step["id"])
            task = {
                "id": f"t{len(tasks) + 1}",
                "priority": "P1",
                "subject": subj,
                "concept_id": step["id"],
                "concept_name": step["name"],
                "action": "先修补漏",
                "evidence": f"{step['depth']} 层先修：{step.get('edge_evidence', '')}" if step.get("edge_evidence") else f"{step['depth']} 层先修",
                "deliverable": _make_deliverable(step["name"], step.get("definition", ""), is_target=False),
            }
            method = suggest_method(subj, "P1")
            if method:
                task["method"] = method["id"]
                task["method_tip"] = method["description"]
            tasks.append(task)

    learning = [
        (cid, data) for cid, data in concepts
        if data.get("state") in LEARNING_STATES and cid not in used_ids
    ]
    learning.sort(key=lambda x: (x[1].get("last_at") or "", x[0]), reverse=True)
    remaining = max_tasks - len(tasks)
    for cid, data in learning[:remaining]:
        subj = subject or _subject_from_id(cid)
        name, definition = _concept_name_and_definition(cid, subj)
        action = _latest_action(data.get("evidence", []))
        task = {
            "id": f"t{len(tasks) + 1}",
            "priority": "P2",
            "subject": subj,
            "concept_id": cid,
            "concept_name": name,
            "action": "继续学习",
            "evidence": "状态为学习中，需要持续投入",
            "deliverable": _make_deliverable(name, definition, is_target=False),
        }
        method = suggest_method(subj, "P2", action=action)
        if method:
            task["method"] = method["id"]
            task["method_tip"] = method["description"]
        tasks.append(task)

    # R0: review tasks from error queue (spaced repetition).
    now = datetime.now(timezone.utc).isoformat()
    due_reviews = [
        (cid, info) for cid, info in error_queue.items()
        if info.get("next_review_at", "") <= now and (subject is None or _subject_from_id(cid) == subject) and cid not in used_ids
    ]
    due_reviews.sort(key=lambda x: x[1].get("next_review_at", ""))
    remaining = max_tasks - len(tasks)
    for cid, info in due_reviews[:min(remaining, max_reviews)]:
        subj = subject or _subject_from_id(cid)
        name, definition = _concept_name_and_definition(cid, subj)
        task = {
            "id": f"t{len(tasks) + 1}",
            "priority": "R0",
            "subject": subj,
            "concept_id": cid,
            "concept_name": name,
            "action": "错题重做",
            "evidence": f"错题本第 {info.get('level', 1)} 级，下次复习 {info.get('next_review_at', '')}",
            "deliverable": f"能独立、限时重做『{name}』相关错题，并说出错因。",
        }
        method = suggest_method(subj, "P2", action="need_error_review") or suggest_method(subj, "P0", action="self_check_failed")
        if method:
            task["method"] = method["id"]
            task["method_tip"] = method["description"]
        tasks.append(task)

    return tasks


def build_plan(state: dict | None = None, subject: str | None = None, error_queue: dict | None = None) -> dict:
    """Build a plan for a single subject or for all subjects."""
    state = state if state is not None else load_state()
    error_queue = error_queue if error_queue is not None else load_error_queue()
    tasks = build_tasks(state, subject=subject, error_queue=error_queue)
    focus_concepts = [t["concept_id"] for t in tasks if t["priority"] == "P0"]
    review_concepts = [t["concept_id"] for t in tasks if t["priority"] == "R0"]
    now = datetime.now(timezone.utc).isoformat()
    return {
        "schema_version": 3,
        "generated_at": now,
        "subject": subject or "all",
        "focus_concepts": focus_concepts,
        "review_concepts": review_concepts,
        "tasks": tasks,
    }


def build_all_plans(state: dict | None = None, error_queue: dict | None = None) -> dict[str, dict]:
    """Build a plan per subject that has concepts in state, plus an aggregate plan."""
    state = state if state is not None else load_state()
    error_queue = error_queue if error_queue is not None else load_error_queue()
    subjects = {_subject_from_id(cid) for cid in state if _subject_from_id(cid)}
    # Also include subjects present only in the error queue.
    for cid in error_queue:
        subj = _subject_from_id(cid)
        if subj:
            subjects.add(subj)
    plans = {}
    for subject in sorted(subjects):
        plans[subject] = build_plan(state, subject=subject, error_queue=error_queue)

    all_tasks = []
    for subject, plan in sorted(plans.items()):
        all_tasks.extend(plan["tasks"])
    all_tasks.sort(key=lambda t: (t["priority"], t["id"]))

    aggregate = build_plan(state, subject=None, error_queue=error_queue)
    aggregate["tasks"] = all_tasks
    aggregate["focus_concepts"] = [t["concept_id"] for t in all_tasks if t["priority"] == "P0"]
    aggregate["review_concepts"] = [t["concept_id"] for t in all_tasks if t["priority"] == "R0"]
    plans["all"] = aggregate
    return plans


def write_plan(plan: dict, path: Path | None = None):
    path = path or PLAN_JSON_PATH
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(plan, ensure_ascii=False, indent=2), encoding="utf-8")


def write_subject_plan(subject: str, plan: dict):
    path = ROOT / "data" / f"learning-plan-{subject}.json"
    write_plan(plan, path)


def main():
    parser = argparse.ArgumentParser(description="Build a learning plan from K12-KGraph + mastery state.")
    parser.add_argument("--state", type=Path, default=STATE_PATH, help="Path to learning-state.json")
    parser.add_argument("--subject", choices=sorted(ALL_SUBJECTS), default=None, help="Generate plan for one subject")
    parser.add_argument("--dry-run", action="store_true", help="Print plan to stdout instead of writing files")
    args = parser.parse_args()

    state = load_state(args.state)
    error_queue = load_error_queue(args.state)

    if args.subject:
        plan = build_plan(state, subject=args.subject, error_queue=error_queue)
        if args.dry_run:
            print(json.dumps(plan, ensure_ascii=False, indent=2))
            return
        write_subject_plan(args.subject, plan)
        print(f"Generated {len(plan['tasks'])} tasks for {args.subject}.")
        return

    plans = build_all_plans(state, error_queue=error_queue)
    if args.dry_run:
        print(json.dumps(plans["all"], ensure_ascii=False, indent=2))
        return

    for subject, plan in plans.items():
        if subject == "all":
            write_plan(plan)
        else:
            write_subject_plan(subject, plan)

    print(f"Generated plans for {len(plans) - 1} subject(s), {len(plans['all']['tasks'])} total tasks.")
    print(f"Updated: {PLAN_JSON_PATH}")


if __name__ == "__main__":
    main()
