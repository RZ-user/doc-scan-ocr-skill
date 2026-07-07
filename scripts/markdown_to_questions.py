# -*- coding: utf-8 -*-
"""Convert OCR Markdown into a simple quiz JSON file."""

from __future__ import annotations

import argparse
import json
import re
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


QUESTION_RE = re.compile(r"^\s*(\d{1,4})\s*[\.、．:：]\s*(.+?)\s*$")
OPTION_RE = re.compile(r"^\s*([A-Ha-h])\s*[\.、．:：]\s*(.+?)\s*$")
ANSWER_RE = re.compile(r"^\s*(?:答案|参考答案|正确答案)\s*[：:]\s*(.+?)\s*$")
EXPLANATION_RE = re.compile(r"^\s*(?:解析|答案解析|说明)\s*[：:]\s*(.*)\s*$")


@dataclass
class DraftQuestion:
    number: str
    stem_lines: list[str]
    source_file: str
    source_line: int
    options: list[dict[str, str]] = field(default_factory=list)
    answer: list[str] = field(default_factory=list)
    explanation_lines: list[str] = field(default_factory=list)
    section: str | None = None


def normalize_answer(raw: str) -> list[str]:
    raw = raw.strip()
    raw = raw.replace("，", ",").replace("、", ",").replace("；", ",").replace(";", ",")
    answers = []
    for part in re.split(r"[\s,]+", raw):
        cleaned = part.strip().upper()
        if re.fullmatch(r"[A-H]", cleaned):
            answers.append(cleaned)
        elif cleaned in {"对", "正确", "TRUE", "T"}:
            answers.append("T")
        elif cleaned in {"错", "错误", "FALSE", "F"}:
            answers.append("F")
    return list(dict.fromkeys(answers))


def infer_type(question: DraftQuestion) -> str:
    if question.answer in (["T"], ["F"]) or {opt["id"] for opt in question.options} == {"T", "F"}:
        return "true_false"
    if len(question.answer) > 1:
        return "multiple"
    return "single"


def normalize_options(question: DraftQuestion) -> list[dict[str, str]]:
    if infer_type(question) == "true_false" and not question.options:
        return [
            {"id": "T", "text": "正确"},
            {"id": "F", "text": "错误"},
        ]

    return question.options


def parse_markdown_file(path: Path) -> list[DraftQuestion]:
    lines = path.read_text(encoding="utf-8").splitlines()
    questions: list[DraftQuestion] = []
    current: DraftQuestion | None = None
    in_explanation = False
    current_section: str | None = None

    for line_number, line in enumerate(lines, start=1):
        stripped = line.strip()
        if not stripped:
            continue

        if stripped.startswith("#"):
            current_section = stripped.lstrip("#").strip()
            continue

        question_match = QUESTION_RE.match(stripped)
        option_match = OPTION_RE.match(stripped)
        answer_match = ANSWER_RE.match(stripped)
        explanation_match = EXPLANATION_RE.match(stripped)

        if question_match:
            if current:
                questions.append(current)
            current = DraftQuestion(
                number=question_match.group(1),
                stem_lines=[question_match.group(2)],
                source_file=str(path),
                source_line=line_number,
                section=current_section,
            )
            in_explanation = False
            continue

        if not current:
            continue

        if option_match and not in_explanation:
            current.options.append({"id": option_match.group(1).upper(), "text": option_match.group(2).strip()})
            continue

        if answer_match:
            current.answer = normalize_answer(answer_match.group(1))
            in_explanation = False
            continue

        if explanation_match:
            first_line = explanation_match.group(1).strip()
            if first_line:
                current.explanation_lines.append(first_line)
            in_explanation = True
            continue

        if in_explanation:
            current.explanation_lines.append(stripped)
        else:
            current.stem_lines.append(stripped)

    if current:
        questions.append(current)

    return questions


def build_json(questions: list[DraftQuestion], input_path: Path) -> dict[str, Any]:
    records = []
    for index, question in enumerate(questions, start=1):
        qid = f"q{index:04d}"
        records.append(
            {
                "id": qid,
                "type": infer_type(question),
                "stem": "\n".join(question.stem_lines).strip(),
                "options": normalize_options(question),
                "answer": question.answer,
                "explanation": "\n".join(question.explanation_lines).strip(),
                "source": {
                    "file": question.source_file,
                    "line": question.source_line,
                    "section": question.section,
                    "originalNumber": question.number,
                },
            }
        )

    return {
        "version": "1.0",
        "source": {
            "input": str(input_path),
            "generatedAt": datetime.now(timezone.utc).isoformat(),
            "generator": "scripts/markdown_to_questions.py",
        },
        "questions": records,
    }


def collect_markdown_files(input_path: Path) -> list[Path]:
    if input_path.is_file():
        return [input_path]
    return sorted(path for path in input_path.rglob("*.md") if path.is_file())


def main() -> None:
    parser = argparse.ArgumentParser(description="Convert OCR Markdown into simple quiz JSON.")
    parser.add_argument("input", help="Markdown file or folder containing Markdown files.")
    parser.add_argument("-o", "--output", default="questions.json", help="Output JSON file.")
    args = parser.parse_args()

    input_path = Path(args.input).expanduser().resolve()
    markdown_files = collect_markdown_files(input_path)
    if not markdown_files:
        raise SystemExit("No Markdown files found.")

    questions: list[DraftQuestion] = []
    for markdown_file in markdown_files:
        questions.extend(parse_markdown_file(markdown_file))

    data = build_json(questions, input_path)
    output_path = Path(args.output).expanduser().resolve()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Wrote {len(data['questions'])} questions to {output_path}")


if __name__ == "__main__":
    main()
