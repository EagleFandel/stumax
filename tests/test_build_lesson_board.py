import json
from pathlib import Path

import pytest

from src.build_lesson_board import validate_lesson, build_lesson


FIXTURE = Path("tests/fixtures/minimal-lesson.json")


def test_validate_lesson_rejects_empty_document():
    with pytest.raises(ValueError, match="lessonId"):
        validate_lesson({})


def test_minimal_lesson_is_valid():
    data = json.loads(FIXTURE.read_text(encoding="utf-8"))
    validate_lesson(data)


@pytest.mark.parametrize("confidence", ["", "certain", "HIGH"])
def test_invalid_mapping_confidence_is_rejected(confidence):
    data = json.loads(FIXTURE.read_text(encoding="utf-8"))
    data["questions"][0]["concepts"][0]["confidence"] = confidence
    with pytest.raises(ValueError, match="confidence"):
        validate_lesson(data)


def test_duplicate_step_ids_are_rejected():
    data = json.loads(FIXTURE.read_text(encoding="utf-8"))
    data["questions"][0]["sections"][1]["id"] = "define"
    with pytest.raises(ValueError, match="duplicate section id"):
        validate_lesson(data)


def test_unsupported_schema_version_is_rejected():
    data = json.loads(FIXTURE.read_text(encoding="utf-8"))
    data["schemaVersion"] = 2
    with pytest.raises(ValueError, match="schemaVersion"):
        validate_lesson(data)


def test_elimination_section_requires_rows():
    data = json.loads(FIXTURE.read_text(encoding="utf-8"))
    data["questions"][0]["sections"].insert(1, {
        "id": "options", "kind": "elimination", "title": "逐项排除"
    })
    with pytest.raises(ValueError, match="rows"):
        validate_lesson(data)


def test_build_inlines_assets_and_escapes_script_end(tmp_path):
    data = json.loads(FIXTURE.read_text(encoding="utf-8"))
    data["questions"][0]["sections"][0]["paragraphs"].append("</script>")
    output = tmp_path / "lesson.html"
    build_lesson(FIXTURE, output, data_override=data)
    page = output.read_text(encoding="utf-8")
    assert "__LESSON_" not in page
    assert "<\\/script>" in page
    assert "https://" not in page
    assert "官能团" in page


REAL_LESSON = Path("examples/chemistry-organic-synthesis-q1.lesson.json")


def test_real_lesson_covers_zero_base_contract():
    data = json.loads(REAL_LESSON.read_text(encoding="utf-8"))
    question = data["questions"][0]
    kinds = {section["kind"] for section in question["sections"]}
    assert {"definition", "reasoning", "comparison", "elimination", "answer"} <= kinds
    concept_ids = {item["id"] for item in question["concepts"]}
    assert "chemistry_bx2_rjb_cpt206" in concept_ids
    assert "chemistry_xzxbx3_rjb_cpt149" in concept_ids
    assert "chemistry_xzxbx3_rjb_cpt167" in concept_ids
    assert "chemistry_xzxbx3_rjb_cpt189" in concept_ids
    assert "原题-p1.png" not in json.dumps(data, ensure_ascii=False)


def test_method_field_is_validated_and_rendered(tmp_path):
    data = json.loads(FIXTURE.read_text(encoding="utf-8"))
    data["questions"][0]["sections"][0]["method"] = "math_five_step"
    output = tmp_path / "lesson.html"
    build_lesson(FIXTURE, output, data_override=data)
    page = output.read_text(encoding="utf-8")
    assert "方法：五步做题思路" in page
    assert "data-method-id=\"math_five_step\"" in page


def test_invalid_method_field_is_rejected():
    data = json.loads(FIXTURE.read_text(encoding="utf-8"))
    data["questions"][0]["sections"][0]["method"] = "nonexistent_method"
    with pytest.raises(ValueError, match="method is invalid"):
        validate_lesson(data)
