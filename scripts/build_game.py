"""Build the self-contained hypothesis testing maze game (index.html).

Usage (from repository root):
    .venv/bin/python scripts/build_game.py
    .venv/bin/python scripts/build_game.py --run-r
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path
from typing import Any

COMPUTED_PATH = Path("data/computed_questions.json")
CONCEPT_PATH = Path("stats_concept_questions.json")
TEMPLATE_PATH = Path("src/game_template.html")
OUTPUT_PATH = Path("index.html")
VALIDATE_SCRIPT = Path(".claude/skills/question-generator/Validate.py")
COMPUTE_R_SCRIPT = Path("Compute.R")

QUESTIONS_PLACEHOLDER = "/*__QUESTIONS_DATA__*/[]"
CONCEPT_PLACEHOLDER = "/*__CONCEPT_QUESTIONS_DATA__*/{}"

REQUIRED_COMPUTED_FIELDS = (
    "id",
    "who",
    "measure",
    "unit",
    "dec",
    "test",
    "h1",
    "alpha",
    "mu0",
    "n",
    "xbar",
    "se",
    "df",
    "stat",
    "crit",
    "p",
    "decision",
    "conclusion",
    "lookup_table",
    "pdf_curve",
)


def run_step(cmd: list[str], label: str) -> None:
    """Run a subprocess step using relative paths and raise on non-zero exit."""
    result = subprocess.run(cmd, check=False, text=True, capture_output=True)
    if result.stdout:
        print(result.stdout.rstrip())
    if result.stderr:
        print(result.stderr.rstrip(), file=sys.stderr)
    if result.returncode != 0:
        raise RuntimeError(f"{label} failed with exit code {result.returncode}")


def validate_computed_questions(data: Any) -> list[dict[str, Any]]:
    """Validate structure and completeness of data/computed_questions.json."""
    if not isinstance(data, list) or not data:
        raise ValueError("data/computed_questions.json must be a non-empty JSON array.")

    for idx, item in enumerate(data, 1):
        if not isinstance(item, dict):
            raise ValueError(f"Question #{idx} is not a JSON object.")
        missing = [field for field in REQUIRED_COMPUTED_FIELDS if field not in item]
        if missing:
            raise ValueError(f"Question #{idx} ({item.get('id', '?')}) missing fields: {missing}")
        if item["test"] not in ("z", "t"):
            raise ValueError(f"Question #{idx} has invalid test={item['test']!r}")
        if item["h1"] not in ("lt", "gt", "ne"):
            raise ValueError(f"Question #{idx} has invalid h1={item['h1']!r}")
        if item["decision"] not in ("reject", "keep"):
            raise ValueError(f"Question #{idx} has invalid decision={item['decision']!r}")

        lookup = item["lookup_table"]
        if not isinstance(lookup, dict) or lookup.get("type") != item["test"]:
            raise ValueError(f"Question #{idx} has mismatched or invalid lookup_table.")
        if lookup["type"] == "z":
            for key in ("row_labels", "col_labels", "upper_tail_matrix", "target_row_idx", "target_col_idx"):
                if key not in lookup:
                    raise ValueError(f"Question #{idx} z lookup_table missing {key!r}")
        else:
            if not isinstance(lookup.get("rows"), list) or not lookup["rows"]:
                raise ValueError(f"Question #{idx} t lookup_table missing non-empty 'rows'")

        pdf = item["pdf_curve"]
        if not isinstance(pdf, dict) or not isinstance(pdf.get("points"), list) or not pdf["points"]:
            raise ValueError(f"Question #{idx} missing non-empty pdf_curve.points")
        if not isinstance(pdf.get("crit_cutoffs"), list) or not pdf["crit_cutoffs"]:
            raise ValueError(f"Question #{idx} missing pdf_curve.crit_cutoffs")

    return data


def validate_concept_questions(data: Any) -> dict[str, Any]:
    """Validate structure and completeness of stats_concept_questions.json."""
    if not isinstance(data, dict):
        raise ValueError("stats_concept_questions.json must be a JSON object.")
    for key in ("title", "total", "questions"):
        if key not in data:
            raise ValueError(f"stats_concept_questions.json missing top-level field {key!r}")
    questions = data["questions"]
    if not isinstance(questions, list) or not questions:
        raise ValueError("stats_concept_questions.json 'questions' must be a non-empty list.")
    if len(questions) != data["total"]:
        raise ValueError(
            f"stats_concept_questions.json total={data['total']} does not match len(questions)={len(questions)}"
        )

    for idx, q in enumerate(questions, 1):
        for key in ("id", "topic", "question", "options", "answer", "explanation"):
            if key not in q:
                raise ValueError(f"Concept question #{idx} missing field {key!r}")
        opts = q["options"]
        if not isinstance(opts, dict) or any(opt not in opts for opt in ("A", "B", "C", "D")):
            raise ValueError(f"Concept question #{idx} must have options A, B, C, D")
        if q["answer"] not in ("A", "B", "C", "D"):
            raise ValueError(f"Concept question #{idx} invalid answer {q['answer']!r}")

    return data


def safe_json_for_script(obj: Any) -> str:
    """Serialize JSON safely for inline <script> embedding by escaping '</'."""
    raw = json.dumps(obj, ensure_ascii=False, separators=(",", ":"))
    return raw.replace("</", "<\\/").replace("\u2028", "\\u2028").replace("\u2029", "\\u2029")


def build(run_r: bool = False) -> None:
    """Validate inputs, optionally execute Compute.R, and build index.html."""
    if not VALIDATE_SCRIPT.exists():
        raise FileNotFoundError(f"Validation script not found: {VALIDATE_SCRIPT}")
    if not TEMPLATE_PATH.exists():
        raise FileNotFoundError(f"Template not found: {TEMPLATE_PATH}")

    venv_python = Path(".venv/bin/python")
    py_exe = venv_python.as_posix() if venv_python.exists() else sys.executable

    if run_r:
        if not COMPUTE_R_SCRIPT.exists():
            raise FileNotFoundError(f"R script not found: {COMPUTE_R_SCRIPT}")
        print("[1/4] Running Rscript Compute.R ...")
        run_step(["Rscript", COMPUTE_R_SCRIPT.as_posix()], "Rscript Compute.R")

    print("[2/4] Running Validate.py ...")
    run_step([py_exe, VALIDATE_SCRIPT.as_posix()], "Validate.py")

    if not COMPUTED_PATH.exists():
        raise FileNotFoundError(f"Missing {COMPUTED_PATH}; run with --run-r or generate it via Compute.R first.")
    if not CONCEPT_PATH.exists():
        raise FileNotFoundError(f"Missing {CONCEPT_PATH}")

    print("[3/4] Validating JSON payloads ...")
    computed_data = validate_computed_questions(json.loads(COMPUTED_PATH.read_text(encoding="utf-8")))
    concept_data = validate_concept_questions(json.loads(CONCEPT_PATH.read_text(encoding="utf-8")))

    print("[4/4] Injecting payloads into index.html ...")
    template = TEMPLATE_PATH.read_text(encoding="utf-8")
    if QUESTIONS_PLACEHOLDER not in template:
        raise ValueError(f"Template missing placeholder: {QUESTIONS_PLACEHOLDER}")
    if CONCEPT_PLACEHOLDER not in template:
        raise ValueError(f"Template missing placeholder: {CONCEPT_PLACEHOLDER}")

    html = template.replace(QUESTIONS_PLACEHOLDER, safe_json_for_script(computed_data), 1)
    html = html.replace(CONCEPT_PLACEHOLDER, safe_json_for_script(concept_data), 1)
    OUTPUT_PATH.write_text(html, encoding="utf-8")

    print(
        f"Built {OUTPUT_PATH} successfully "
        f"({len(computed_data)} hypothesis scenarios, {len(concept_data['questions'])} concept questions)."
    )


def main() -> int:
    parser = argparse.ArgumentParser(description="Build self-contained index.html from template and JSON datasets.")
    parser.add_argument(
        "--run-r",
        action="store_true",
        help="Run 'Rscript Compute.R' before validating and building index.html.",
    )
    args = parser.parse_args()
    try:
        build(run_r=args.run_r)
    except Exception as exc:
        print(f"Build error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
