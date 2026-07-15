from pathlib import Path


CSS = Path("references/lesson-board/styles.css")
TEMPLATE = Path("references/lesson-board/template.html")


def test_style_uses_approved_tokens_and_reading_size():
    css = CSS.read_text(encoding="utf-8")
    for value in ["#F4F2EB", "#FCFBF8", "#1B365D", "#2F6555", "#956A2D", "#8A4440"]:
        assert value in css
    assert "font-size: 17px" in css
    assert "line-height: 1.75" in css


def test_style_avoids_forbidden_decoration():
    css = CSS.read_text(encoding="utf-8").lower()
    assert "linear-gradient" not in css
    assert "radial-gradient" not in css
    assert "border-radius: 999" not in css


def test_template_has_accessible_landmarks_and_build_markers():
    page = TEMPLATE.read_text(encoding="utf-8")
    for marker in ["__LESSON_STYLES__", "__LESSON_CONTENT__", "__LESSON_DATA__", "__LESSON_RUNTIME__"]:
        assert marker in page
    assert '<main id="lesson-main"' in page
    assert 'aria-live="polite"' in page
