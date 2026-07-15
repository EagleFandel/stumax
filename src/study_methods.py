from __future__ import annotations

import json
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
METHODS_PATH = ROOT / "data" / "study-methods.json"

_methods: dict[str, dict] | None = None


def load_methods() -> dict[str, dict]:
    """Load the study-methods library and index by method id."""
    global _methods
    if _methods is None:
        data = json.loads(METHODS_PATH.read_text(encoding="utf-8"))
        _methods = {m["id"]: m for m in data.get("methods", [])}
    return _methods


def get_method(method_id: str) -> dict | None:
    """Return a method by id, or None if not found."""
    return load_methods().get(method_id)


def list_methods(subject: str | None = None, priority: str | None = None, action: str | None = None) -> list[dict]:
    """Filter methods by subject, priority, and/or action."""
    methods = load_methods().values()
    result = []
    for m in methods:
        if subject and subject not in m.get("subjects", []):
            continue
        if priority and priority not in m.get("priorities", []):
            continue
        if action and action not in m.get("actions", []):
            continue
        result.append(m)
    return result


def _score_method(m: dict, subject: str, priority: str, action: str | None) -> int:
    """Score how well a method matches the context. Higher is better."""
    score = 0
    subjects = m.get("subjects", [])
    priorities = m.get("priorities", [])
    actions = m.get("actions", [])

    if subject in subjects:
        score += 10
    if priority in priorities:
        score += 5
    if action and action in actions:
        score += 20
    # Methods that accept any action (general) are lower priority than targeted ones
    if not actions:
        score -= 2
    return score


def suggest_method(subject: str, priority: str, action: str | None = None, preferred_id: str | None = None) -> dict | None:
    """Suggest the best study method for a given context.

    If preferred_id is provided and matches the filter, return it.
    Otherwise pick the highest-scoring method from the library.
    """
    if preferred_id:
        preferred = get_method(preferred_id)
        if preferred and subject in preferred.get("subjects", []) and priority in preferred.get("priorities", []):
            return preferred

    candidates = list_methods(subject=subject, priority=priority)
    if action:
        action_matched = [m for m in candidates if action in m.get("actions", [])]
        if action_matched:
            candidates = action_matched

    if not candidates:
        return None

    candidates.sort(key=lambda m: _score_method(m, subject, priority, action), reverse=True)
    return candidates[0]


def method_tip(method_id: str) -> str:
    """Return a one-line tip for a method."""
    m = get_method(method_id)
    if not m:
        return ""
    return m.get("description", "")


def main():
    import sys
    if len(sys.argv) < 3:
        print("Usage: python -m src.study_methods <subject> <priority> [action]")
        return
    subject, priority = sys.argv[1], sys.argv[2]
    action = sys.argv[3] if len(sys.argv) > 3 else None
    m = suggest_method(subject, priority, action)
    if m:
        print(f"{m['id']}: {m['name']}")
        print(m.get("description", ""))
    else:
        print("No matching method found.")


if __name__ == "__main__":
    main()
