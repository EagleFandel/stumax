from __future__ import annotations

import json
from collections import defaultdict, deque
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
K12_DATA_DIR = ROOT / "data" / "k12kgraph"

# Subjects that have K12-KGraph JSON data.
K12_SUBJECTS = {"math", "physics", "chemistry", "biology"}

# Subjects supported by the planner but without a K12-KGraph.
NON_K12_SUBJECTS = {"chinese", "english", "politics"}

ALL_SUBJECTS = K12_SUBJECTS | NON_K12_SUBJECTS


def _subject_from_id(concept_id: str) -> str | None:
    """Infer subject from a concept id prefix like 'chemistry_*' or 'math_*'."""
    if not concept_id or "_" not in concept_id:
        return None
    prefix = concept_id.split("_", 1)[0]
    return prefix if prefix in ALL_SUBJECTS else None


class K12SubjectGraph:
    """K12-KGraph loader and query for one subject."""

    def __init__(self, subject: str, path: Path | None = None):
        if subject not in K12_SUBJECTS:
            raise ValueError(f"Unsupported K12 subject: {subject}")
        self.subject = subject
        self.path = path or K12_DATA_DIR / f"K12-KGraph_subject_specific_KG_{subject}.json"
        self._nodes: dict[str, dict] = {}
        self._edges_by_target: dict[str, list[dict]] = defaultdict(list)
        self._edges_by_source: dict[str, list[dict]] = defaultdict(list)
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
        """Return related concepts via non-prerequisite edges."""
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


# Per-subject singleton cache.
_graphs: dict[str, K12SubjectGraph] = {}


def get_graph(subject: str) -> K12SubjectGraph:
    if subject not in _graphs:
        _graphs[subject] = K12SubjectGraph(subject)
    return _graphs[subject]


def resolve_subject(concept_id: str, subject: str | None = None) -> str | None:
    """Return explicit subject or infer it from the concept id prefix."""
    if subject:
        return subject
    return _subject_from_id(concept_id)


def has_k12_graph(concept_id: str, subject: str | None = None) -> bool:
    return resolve_subject(concept_id, subject) in K12_SUBJECTS


def get_node(concept_id: str, subject: str | None = None) -> dict | None:
    subj = resolve_subject(concept_id, subject)
    if subj not in K12_SUBJECTS:
        return None
    return get_graph(subj).get_node(concept_id)


def get_prerequisites(concept_id: str, subject: str | None = None, max_depth: int = 3, stop_ids: set | None = None) -> list:
    subj = resolve_subject(concept_id, subject)
    if subj not in K12_SUBJECTS:
        return []
    return get_graph(subj).get_prerequisites(concept_id, max_depth=max_depth, stop_ids=stop_ids)


def get_related(concept_id: str, subject: str | None = None) -> list:
    subj = resolve_subject(concept_id, subject)
    if subj not in K12_SUBJECTS:
        return []
    return get_graph(subj).get_related(concept_id)


# Backwards-compatible chemistry-only aliases.
K12_CHEMISTRY = K12_DATA_DIR / "K12-KGraph_subject_specific_KG_chemistry.json"


class K12ChemistryGraph(K12SubjectGraph):
    def __init__(self, path: Path = K12_CHEMISTRY):
        super().__init__("chemistry", path)


def _get_graph() -> K12SubjectGraph:
    return get_graph("chemistry")
