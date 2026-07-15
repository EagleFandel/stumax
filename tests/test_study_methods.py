import pytest

from src.study_methods import get_method, list_methods, load_methods, suggest_method


def test_load_methods_returns_indexed_dict():
    methods = load_methods()
    assert "three_color_pen" in methods
    assert "stopwatch_practice" in methods
    assert methods["three_color_pen"]["name"] == "三色笔刷题法"


def test_get_method_returns_none_for_unknown():
    assert get_method("nonexistent") is None


def test_list_methods_filters_by_subject():
    math_methods = list_methods(subject="math")
    assert all("math" in m["subjects"] for m in math_methods)


def test_suggest_method_prefers_action_match():
    m = suggest_method("math", "P0", action="not_understood")
    assert m is not None
    assert "not_understood" in m["actions"]


def test_suggest_method_falls_back_to_priority_match():
    m = suggest_method("math", "P1")
    assert m is not None
    assert "P1" in m["priorities"]


def test_suggest_method_respects_preferred_id():
    preferred = suggest_method("math", "P0", preferred_id="math_five_step")
    assert preferred["id"] == "math_five_step"


def test_suggest_method_for_english_timed_practice():
    m = suggest_method("english", "P2", action="need_timed_practice")
    assert m is not None
    assert "need_timed_practice" in m["actions"]


def test_suggest_method_for_chinese_method_hint():
    m = suggest_method("chinese", "P0", action="need_method_hint")
    assert m is not None
    assert "chinese" in m["subjects"]
