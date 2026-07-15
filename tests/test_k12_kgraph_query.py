from src.k12_kgraph_query import get_node, get_prerequisites, get_related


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
