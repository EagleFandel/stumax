from __future__ import annotations

import json
from collections import defaultdict, deque
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
K12_CHEMISTRY = ROOT / "data" / "k12kgraph" / "K12-KGraph_subject_specific_KG_chemistry.json"


class K12ChemistryGraph:
    def __init__(self, path: Path = K12_CHEMISTRY):
        self.path = path
        self._nodes = {}
        self._edges_by_target = defaultdict(list)
        self._edges_by_source = defaultdict(list)
        self._loaded = False

    def _load(self):
        if self._loaded:
            return
        data = json.loads(self.path.read_text(encoding="utf-8"))
        for node in data.get("nodes", []):
            self._nodes[node["id"]] = node
        for edge in data.get("edges", []):
            if "target" in edge:
                self._edges_by_target[edge["target"]].append(edge)
                self._edges_by_source[edge["source"]].append(edge)
            elif "target_name_to_ids" in edge:
                # Some edges (e.g. tests_concept / tests_skill) encode one-to-many
                # target mappings as a list; expand them so lookups work.
                for target_ref in edge["target_name_to_ids"]:
                    expanded = {**edge, "target": target_ref["target"], "target_name": target_ref["target_name"]}
                    self._edges_by_target[expanded["target"]].append(expanded)
                    self._edges_by_source[expanded["source"]].append(expanded)
        self._loaded = True

    def get_node(self, concept_id: str) -> dict | None:
        self._load()
        return self._nodes.get(concept_id)

    def get_prerequisites(self, concept_id: str, max_depth: int = 3, stop_ids: set | None = None) -> list:
        """Return prerequisite chain for concept_id.

        Edge semantics: source --prerequisites_for--> target means source is a prerequisite of target.
        Therefore to learn target, you must first learn source.
        """
        self._load()
        stop_ids = stop_ids or set()
        results = []
        visited = {concept_id}
        queue = deque([(concept_id, 0)])

        while queue:
            current, depth = queue.popleft()
            if depth >= max_depth:
                continue
            for edge in self._edges_by_target.get(current, []):
                if edge.get("type") != "prerequisites_for":
                    continue
                source = edge["source"]
                if source in visited or source in stop_ids:
                    continue
                visited.add(source)
                node = self._nodes.get(source)
                if node is None:
                    continue
                results.append({
                    "id": source,
                    "name": node.get("name", source),
                    "definition": node.get("properties", {}).get("definition", ""),
                    "importance": node.get("properties", {}).get("importance", ""),
                    "depth": depth + 1,
                    "edge_evidence": edge.get("properties", {}).get("evidence", ""),
                })
                queue.append((source, depth + 1))
        return results

    def get_related(self, concept_id: str) -> list:
        """Return related concepts via appears_in / relates_to / is_part_of edges."""
        self._load()
        results = []
        for edge in self._edges_by_source.get(concept_id, []) + self._edges_by_target.get(concept_id, []):
            if edge.get("type") in ("prerequisites_for",):
                continue
            other = edge["source"] if edge["target"] == concept_id else edge["target"]
            node = self._nodes.get(other)
            if node is None:
                continue
            results.append({
                "id": other,
                "name": node.get("name", other),
                "relation": edge.get("type"),
            })
        return results


# Module-level singleton for convenience
_graph = None


def _get_graph() -> K12ChemistryGraph:
    global _graph
    if _graph is None:
        _graph = K12ChemistryGraph()
    return _graph


def get_node(concept_id: str) -> dict | None:
    return _get_graph().get_node(concept_id)


def get_prerequisites(concept_id: str, max_depth: int = 3, stop_ids: set | None = None) -> list:
    return _get_graph().get_prerequisites(concept_id, max_depth=max_depth, stop_ids=stop_ids)


def get_related(concept_id: str) -> list:
    return _get_graph().get_related(concept_id)
