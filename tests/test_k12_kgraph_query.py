import pytest

from src.k12_kgraph_query import (
    ALL_SUBJECTS,
    K12_SUBJECTS,
    get_graph,
    get_node,
    get_prerequisites,
    get_related,
    has_k12_graph,
    resolve_subject,
)


def test_get_node_for_known_concept():
    node = get_node("chemistry_9a_rjb_cpt1")
    assert node is not None
    assert node["name"] == "物质"


def test_get_node_for_unknown_concept():
    assert get_node("chemistry_nonexistent") is None


def test_get_prerequisites_returns_chain():
    # "物质的变化" has "物质" as prerequisite
    prereqs = get_prerequisites("chemistry_9a_rjb_cpt2", max_depth=2)
    ids = {p["id"] for p in prereqs}
    assert "chemistry_9a_rjb_cpt1" in ids


def test_get_prerequisites_respects_stop_ids():
    prereqs = get_prerequisites("chemistry_9a_rjb_cpt2", max_depth=2, stop_ids={"chemistry_9a_rjb_cpt1"})
    ids = {p["id"] for p in prereqs}
    assert "chemistry_9a_rjb_cpt1" not in ids


def test_get_related_includes_non_prereq():
    related = get_related("chemistry_9a_rjb_cpt2")
    assert len(related) > 0
    assert all(r["relation"] != "prerequisites_for" for r in related)


@pytest.mark.parametrize("subject", sorted(K12_SUBJECTS))
def test_subject_graph_loads(subject):
    graph = get_graph(subject)
    assert graph.subject == subject
    graph._load()
    assert len(graph._nodes) > 0


def test_resolve_subject_from_concept_id():
    assert resolve_subject("math_9a_rjb_cpt16") == "math"
    assert resolve_subject("physics_8b_rjb_skl3") == "physics"
    assert resolve_subject("biology_7a_rjb_cpt11") == "biology"
    assert resolve_subject("chemistry_9a_rjb_cpt1") == "chemistry"
    assert resolve_subject("chinese_reading_main_idea") == "chinese"
    assert resolve_subject("english_reading_inference") == "english"
    assert resolve_subject("politics_econ_public_ownership") == "politics"
    assert resolve_subject("unknown_id") is None
    assert resolve_subject("no_underscore") is None


def test_has_k12_graph_for_supported_subjects():
    assert has_k12_graph("math_9a_rjb_cpt16") is True
    assert has_k12_graph("chemistry_9a_rjb_cpt1") is True
    assert has_k12_graph("chinese_reading_main_idea") is False
    assert has_k12_graph("english_reading_inference") is False
    assert has_k12_graph("politics_econ_public_ownership") is False


def test_get_prerequisites_for_math():
    prereqs = get_prerequisites("math_9a_rjb_cpt16", subject="math", max_depth=2)
    assert isinstance(prereqs, list)
    for p in prereqs:
        assert p["id"].startswith("math_")


def test_get_node_for_physics():
    node = get_node("physics_8b_rjb_skl3", subject="physics")
    assert node is not None
    assert "受力分析" in node["name"]
