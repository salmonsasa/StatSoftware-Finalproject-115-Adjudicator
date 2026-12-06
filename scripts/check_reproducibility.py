"""Verify Python environment, relative paths, RNG recording, and public example schema.

Run from the repository root:
    .venv/bin/python scripts/check_reproducibility.py
"""

from __future__ import annotations

import json
import platform
import random
import sys
from pathlib import Path

REQUIRED_FIELDS = [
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
    "sigma",
    "s",
    "rumor_type",
]
FORBIDDEN_ANSWER_FIELDS = {"stat", "crit", "p", "decision", "df"}


def validate_questions_schema(path: Path) -> list[str]:
    """Validate a question list JSON file using the same rules as Validate.py."""
    questions = json.loads(path.read_text(encoding="utf-8"))
    errs: list[str] = []
    for idx, item in enumerate(questions, 1):
        tag = f"第 {idx} 題"
        missing = [k for k in REQUIRED_FIELDS if k not in item]
        if missing:
            errs.append(f"{tag}：缺少欄位 {missing}")
            continue
        forbidden = FORBIDDEN_ANSWER_FIELDS & set(item)
        if forbidden:
            errs.append(f"{tag}：不能包含答案欄位 {sorted(forbidden)}")
        if item["test"] not in ("z", "t"):
            errs.append(f"{tag}：test 必須是 z 或 t")
        if item["h1"] not in ("gt", "lt", "ne"):
            errs.append(f"{tag}：h1 必須是 gt、lt 或 ne")
        if item["alpha"] not in (0.1, 0.05, 0.01):
            errs.append(f"{tag}：alpha 必須是 0.1、0.05 或 0.01")
        sd = item["sigma"] if item["test"] == "z" else item["s"]
        if not (isinstance(sd, (int, float)) and sd > 0):
            errs.append(f"{tag}：需要正的 {'sigma' if item['test'] == 'z' else 's'}")
        if item["xbar"] == item["mu0"]:
            errs.append(f"{tag}：xbar 不可等於 mu0")
    return errs


def main() -> int:
    config_path = Path("config/reproducibility.json")
    example_path = Path("data/example_questions.json")

    if not config_path.exists() or not example_path.exists():
        print("錯誤：請於專案根目錄執行，找不到 config/reproducibility.json 或 data/example_questions.json。", file=sys.stderr)
        return 1

    cfg = json.loads(config_path.read_text(encoding="utf-8"))
    seed = int(cfg["rng"]["python"]["default_seed"])
    draws = 5

    rng = random.Random(seed)
    sample_vals = [rng.gauss(0.0, 1.0) for _ in range(draws)]

    errs = validate_questions_schema(example_path)
    if errs:
        print("公開示例驗證失敗：", errs, file=sys.stderr)
        return 1

    print(f"Python version : {sys.version.split()[0]} ({platform.platform()})")
    print(f"Executable     : {Path(sys.executable).name}")
    print(f"RNG method     : random.Random({seed}).gauss(0, 1) [MT19937], draws={draws}")
    print("RNG sample     :", ", ".join(f"{v:.8f}" for v in sample_vals))
    print("Cross-lang note: 跨語言同種子不保證同序列（R 與 Python 需透過資料快照交接）。")
    print(f"Schema check   : {example_path.as_posix()} PASSED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
