from __future__ import annotations

import argparse
import html
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from src.study_methods import get_method


ALLOWED_CONFIDENCE = {"high", "medium", "low"}
ALLOWED_SECTION_KINDS = {"definition", "reasoning", "rule", "example", "comparison", "elimination", "answer"}


def require(mapping, key, path):
    value = mapping.get(key)
    if value is None or value == "" or value == []:
        raise ValueError(f"{path}.{key} is required")
    return value


def validate_lesson(data):
    require(data, "lessonId", "lesson")
    require(data, "schemaVersion", "lesson")
    if data["schemaVersion"] != 1:
        raise ValueError("lesson.schemaVersion must be 1")
    require(data, "subject", "lesson")
    require(data, "title", "lesson")
    questions = require(data, "questions", "lesson")
    question_ids = set()
    for question in questions:
        qid = require(question, "id", "question")
        if qid in question_ids:
            raise ValueError(f"duplicate question id: {qid}")
        question_ids.add(qid)
        for key in ("title", "objective", "bookReference", "concepts", "sections", "selfCheck"):
            require(question, key, f"question.{qid}")
        for concept in question["concepts"]:
            require(concept, "id", f"question.{qid}.concept")
            require(concept, "name", f"question.{qid}.concept")
            if concept.get("confidence") not in ALLOWED_CONFIDENCE:
                raise ValueError(f"question.{qid}.concept.confidence is invalid")
        section_ids = set()
        for section in question["sections"]:
            sid = require(section, "id", f"question.{qid}.section")
            if sid in section_ids:
                raise ValueError(f"duplicate section id: {sid}")
            section_ids.add(sid)
            if section.get("method") and not get_method(section["method"]):
                raise ValueError(f"question.{qid}.section.{sid}.method is invalid")
            if section.get("kind") not in ALLOWED_SECTION_KINDS:
                raise ValueError(f"question.{qid}.section.{sid}.kind is invalid")
            required_by_kind = {
                "comparison": ("before", "after"),
                "elimination": ("rows",),
                "answer": ("answer", "evidence"),
            }
            for key in required_by_kind.get(section["kind"], ()):
                require(section, key, f"question.{qid}.section.{sid}")
        check = question["selfCheck"]
        require(check, "id", f"question.{qid}.selfCheck")
        choices = require(check, "choices", f"question.{qid}.selfCheck")
        index = check.get("correctIndex")
        if not isinstance(index, int) or not 0 <= index < len(choices):
            raise ValueError(f"question.{qid}.selfCheck.correctIndex is invalid")


BOARD_DIR = ROOT / "references" / "lesson-board"


def esc(value):
    return html.escape(str(value), quote=True)


def render_kind_payload(section):
    parts = [f"<p>{esc(p)}</p>" for p in section.get("paragraphs", [])]
    if section.get("examples"):
        examples = "".join(
            f'<li><code>{esc(item["formula"])}</code><span>{esc(item["label"])}</span></li>'
            for item in section["examples"]
        )
        parts.append(f'<ul class="concept-examples">{examples}</ul>')
    if section.get("equation"):
        parts.append(f'<div class="chem-equation">{esc(section["equation"])}</div>')
    if section["kind"] == "comparison":
        before = section["before"]
        after = section["after"]
        parts.append(
            f'<div class="comparison"><div><strong>{esc(before["title"])}</strong><p>{esc(before["text"])}</p></div>'
            f'<span aria-hidden="true">→</span><div><strong>{esc(after["title"])}</strong><p>{esc(after["text"])}</p></div></div>'
        )
    if section["kind"] == "elimination":
        rows = "".join(
            f'<tr class="{"is-correct" if row["correct"] else "is-wrong"}"><th>{esc(row["option"])}</th>'
            f'<td>{esc(row["feature"])}</td><td>{esc(row["verdict"])}</td></tr>'
            for row in section["rows"]
        )
        parts.append(f'<table><thead><tr><th>选项</th><th>特征</th><th>本题判断</th></tr></thead><tbody>{rows}</tbody></table>')
    if section["kind"] == "answer":
        parts.append(f'<p class="answer-value">{esc(section["answer"])}</p><p>{esc(section["evidence"])}</p>')
    return "".join(parts)


def _method_tag(method_id: str | None) -> str:
    if not method_id:
        return ""
    method = get_method(method_id)
    if not method:
        return ""
    name = method.get("name", method_id)
    return f'<span class="method-tag" data-method-id="{esc(method_id)}" title="{esc(method.get("description", ""))}">方法：{esc(name)}</span>'


def render_section(question, section):
    concepts = esc(json.dumps([c["id"] for c in question["concepts"]], ensure_ascii=False))
    payload = render_kind_payload(section)
    method_tag = _method_tag(section.get("method"))
    return (
        f'<section class="lesson-section kind-{esc(section["kind"])}" id="{esc(section["id"])}">'
        f'<p class="section-kind">{esc(section["kind"])}</p><h2>{esc(section["title"])}</h2>{method_tag}'
        f'{payload}'
        f'<div class="step-feedback-row">'
        f'<button type="button" class="step-feedback" data-feedback-action="not_understood" '
        f'data-step-id="{esc(section["id"])}" data-concept-ids="{concepts}">这一步没看懂</button>'
        f'<button type="button" class="step-feedback secondary" data-feedback-action="need_method_hint" '
        f'data-step-id="{esc(section["id"])}" data-concept-ids="{concepts}">需要方法提示</button>'
        f'<button type="button" class="step-feedback secondary" data-feedback-action="need_timed_practice" '
        f'data-step-id="{esc(section["id"])}" data-concept-ids="{concepts}">限时训练</button>'
        f'<button type="button" class="step-feedback secondary" data-feedback-action="need_error_review" '
        f'data-step-id="{esc(section["id"])}" data-concept-ids="{concepts}">加入错题本</button>'
        f'</div>'
        '</section>'
    )


def render_question(question):
    sections = "".join(render_section(question, section) for section in question["sections"])
    check = question["selfCheck"]
    choices = "".join(
        f'<button type="button" data-self-check-index="{index}">{esc(choice)}</button>'
        for index, choice in enumerate(check["choices"])
    )
    return (
        f'<article class="question" data-question-id="{esc(question["id"])}">'
        f'<p class="objective">{esc(question["objective"])}</p>'
        f'<div class="book-reference"><strong>对照纸质题：</strong>{esc(question["bookReference"])}</div>'
        f'{sections}<section class="self-check" data-check-id="{esc(check["id"])}" '
        f'data-correct-index="{check["correctIndex"]}"><h2>30 秒自检</h2>'
        f'<p>{esc(check["prompt"])}</p><div class="self-check-choices">{choices}</div>'
        f'<p class="self-check-result" aria-live="polite"></p></section></article>'
    )


def safe_json(data):
    return json.dumps(data, ensure_ascii=False).replace("</script>", "<\\/script>")


def build_lesson(source, output, data_override=None):
    data = data_override or json.loads(Path(source).read_text(encoding="utf-8"))
    validate_lesson(data)
    template = (BOARD_DIR / "template.html").read_text(encoding="utf-8")
    styles = (BOARD_DIR / "styles.css").read_text(encoding="utf-8")
    runtime = (BOARD_DIR / "runtime.mjs").read_text(encoding="utf-8")
    nav = "".join(f'<button type="button" data-question-target="{esc(q["id"])}">{esc(q["title"])}</button>' for q in data["questions"])
    content = "".join(render_question(q) for q in data["questions"])
    rail = '<ol class="rail-steps"><li>术语</li><li>识别</li><li>推理</li><li>辨析</li><li>自检</li></ol>'
    page = (template.replace("__LESSON_TITLE__", esc(data["title"]))
        .replace("__LESSON_STYLES__", styles)
        .replace("__QUESTION_NAV__", nav)
        .replace("__LESSON_CONTENT__", content)
        .replace("__LESSON_RAIL__", rail)
        .replace("__LESSON_DATA__", safe_json(data))
        .replace("__LESSON_RUNTIME__", runtime))
    output = Path(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(page, encoding="utf-8")


def parse_args():
    parser = argparse.ArgumentParser()
    parser.add_argument("lesson", type=Path)
    parser.add_argument("--output", required=True, type=Path)
    return parser.parse_args()


def main():
    args = parse_args()
    build_lesson(args.lesson, args.output)
    print(f"Built: {args.output.resolve()}")


if __name__ == "__main__":
    main()
