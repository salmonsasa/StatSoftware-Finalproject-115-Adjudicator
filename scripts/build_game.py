"""Build the self-contained hypothesis testing maze game (index.html).

Usage (from repository root):
    .venv/bin/python scripts/build_game.py
    .venv/bin/python scripts/build_game.py --run-r
"""

from __future__ import annotations

import argparse
import base64
import json
import subprocess
import sys
import tempfile
import math
from pathlib import Path
from typing import Any

COMPUTED_PATH = Path("data/computed_questions.json")
CONCEPT_PATH = Path("data/stats_concept_questions.json")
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
    "cumulative", "crit_cutoffs",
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

        for key in ("stat", "se", "p", "crit", "df"):
            if type(item[key]) not in (float, int) or not math.isfinite(item[key]):
                raise ValueError(f"Question #{idx}: invalid {key}")
        if item["se"] <= 0 or not 0 <= item["p"] <= 1 or item["df"] != item["n"] - 1:
            raise ValueError(f"Question #{idx}: invalid SE/p/df")
        direction = item["h1"]
        k = item["crit"]
        expected = [-k, k] if direction == "ne" else [k]
        signed = -item["stat"] if direction == "lt" else (
            abs(item["stat"]) if direction == "ne" else item["stat"])
        if (item["crit_cutoffs"] != expected or (k < 0) != (direction == "lt")
                or not math.isclose(item["cumulative"], 1-item["alpha"]/(2 if direction == "ne" else 1))
                or (not math.isclose(signed, abs(k), abs_tol=1e-14, rel_tol=0)
                    and (signed > abs(k)) != (item["decision"] == "reject"))):
            raise ValueError(f"Question #{idx}: invalid critical region")
        pdf = item["pdf_curve"]
        if (len(pdf["points"]) != 161 or pdf["x_min"] >= -abs(k) or pdf["x_max"] <= abs(k)
                or any(not math.isfinite(p["x"]) or not math.isfinite(p["y"]) for p in pdf["points"])):
            raise ValueError(f"Question #{idx}: invalid density curve")
    return data


def validate_tables(tables):
    if tables["columns"] != [.5,.75,.8,.85,.9,.95,.975,.99,.995,.999,.9995]:
        raise ValueError("Invalid t columns")
    for name, height, width in [("z", 35, 10), ("t", 199, 11)]:
        matrix = tables[name]
        if len(matrix) != height:
            raise ValueError(f"Invalid {name} rows")
        for row in matrix:
            if (len(row) != width or any(type(x) not in (float, int) or not math.isfinite(x)
                    or x < 0 for x in row) or row != sorted(row)):
                raise ValueError(f"Invalid {name} row")
    if (tables["z"][19][6] != .975 or tables["t"][9][5:7] != [1.812, 2.228]
            or any(v != round(.5*(1+math.erf(i/100/math.sqrt(2))),4)
                   for i,v in enumerate(sum(tables["z"], [])))):
        raise ValueError("Incorrect cumulative tables")


def validate_concept_questions(data: Any) -> dict[str, Any]:
    """Validate structure and completeness of data/stats_concept_questions.json."""
    if not isinstance(data, dict):
        raise ValueError("data/stats_concept_questions.json must be a JSON object.")
    for key in ("title", "total", "questions"):
        if key not in data:
            raise ValueError(f"data/stats_concept_questions.json missing top-level field {key!r}")
    questions = data["questions"]
    if not isinstance(questions, list) or not questions:
        raise ValueError("data/stats_concept_questions.json 'questions' must be a non-empty list.")
    if len(questions) != data["total"]:
        raise ValueError(
            f"data/stats_concept_questions.json total={data['total']} does not match len(questions)={len(questions)}"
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
    raw = json.dumps(obj, allow_nan=False, ensure_ascii=False, separators=(",", ":"))
    return raw.replace("</", "<\\/").replace("\u2028", "\\u2028").replace("\u2029", "\\u2029")


def load_guide():
    guide = json.loads(Path("src/guide.json").read_text(encoding="utf-8"))
    pages = guide["pages"]
    used = set()
    for section in ("quick", "reference", "walkthrough"):
        if not guide[section] or not set(guide[section]) <= pages.keys():
            raise ValueError(f"Invalid guide section: {section}")
        used.update(guide[section])
    if used != pages.keys():
        raise ValueError("Unused guide page")
    guide["images"] = {}
    for key, lines in pages.items():
        if not key.replace("-", "").isalpha() or len(lines) != 4 or not all(lines):
            raise ValueError(f"Invalid guide page: {key}")
        path = Path("src/assets/guide") / f"{key}.jpg"
        raw = path.read_bytes()
        if not raw.startswith(b"\xff\xd8") or not raw.endswith(b"\xff\xd9"):
            raise ValueError(f"Invalid JPEG: {path}")
        guide["images"][key] = "data:image/jpeg;base64," + base64.b64encode(raw).decode("ascii")
    return guide


def build(run_r: bool = False) -> None:
    """Validate inputs, optionally execute Compute.R, and build index.html."""
    if not VALIDATE_SCRIPT.exists():
        raise FileNotFoundError(f"Validation script not found: {VALIDATE_SCRIPT}")
    if not TEMPLATE_PATH.exists():
        raise FileNotFoundError(f"Template not found: {TEMPLATE_PATH}")

    venv_python = Path(".venv/bin/python")
    py_exe = venv_python.as_posix() if venv_python.exists() else sys.executable

    run_step([py_exe, str(VALIDATE_SCRIPT)], "Validate.py")
    source = json.loads(Path("data/questions.json").read_text(encoding="utf-8"))
    with tempfile.TemporaryDirectory(dir=".") as temp:
        staged = Path(temp) / COMPUTED_PATH.name
        if run_r:
            run_step(["Rscript", str(COMPUTE_R_SCRIPT), str(staged)], "Rscript Compute.R")
        path = staged if run_r else COMPUTED_PATH
        bundle = json.loads(path.read_text(encoding="utf-8"))
        validate_tables(bundle["tables"])
        computed_data = validate_computed_questions(bundle["questions"])
        derived = set("se df stat crit p decision conclusion cumulative crit_cutoffs pdf_curve".split())
        originals = [{k: v for k, v in q.items() if k not in derived} for q in computed_data]
        if originals != source or any(type(v) is bool for q in originals for v in q.values()):
            raise ValueError("答案與來源不符，請使用 --run-r 重算")
        concept_data = validate_concept_questions(json.loads(CONCEPT_PATH.read_text(encoding="utf-8")))
        html = TEMPLATE_PATH.read_text(encoding="utf-8")
        for name in ("gate", "tiles"):
            encoded = base64.b64encode(Path(f"src/assets/images/{name}.jpg").read_bytes()).decode("ascii")
            html = html.replace(f"__{name.upper()}__", encoded)
        for token, payload in [("/*__GUIDE__*/{}", load_guide()), ("/*__TABLES__*/{}", bundle["tables"]), (QUESTIONS_PLACEHOLDER, computed_data), (CONCEPT_PLACEHOLDER, concept_data)]:
            if html.count(token) != 1:
                raise ValueError(f"Invalid placeholder: {token}")
            html = html.replace(token, safe_json_for_script(payload))
        output = Path(temp) / OUTPUT_PATH.name
        output.write_text(html, encoding="utf-8")
        backup = Path(temp) / "previous"
        if run_r:
            if COMPUTED_PATH.exists():
                backup.write_bytes(COMPUTED_PATH.read_bytes())
            staged.replace(COMPUTED_PATH)
        try:
            output.replace(OUTPUT_PATH)
        except OSError:
            if run_r:
                if backup.exists():
                    backup.replace(COMPUTED_PATH)
                else:
                    COMPUTED_PATH.unlink()
            raise

    print(
        f"Built {OUTPUT_PATH} successfully "
        f"({len(computed_data)} hypothesis scenarios, {len(concept_data['questions'])} concept questions)."
    )


def main() -> int:
    parser = argparse.ArgumentParser(description="Build self-contained index.html from template and JSON datasets.")
    parser.add_argument(
        "--run-r",
        action="store_true",
        help="Validate inputs, recompute with R, then build index.html.",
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
