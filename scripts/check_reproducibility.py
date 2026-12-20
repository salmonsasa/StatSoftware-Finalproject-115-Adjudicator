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

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / ".claude/skills/question-generator"))
from Validate import validate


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

    for path in (Path("data/questions.json"), example_path):
        try:
            errs = validate(json.loads(path.read_text(encoding="utf-8")))
        except (OSError, ValueError) as exc:
            errs = [str(exc)]
        if errs:
            print(f"{path} 驗證失敗：", *errs, sep="\n", file=sys.stderr)
            return 1
        print(f"Schema check   : {path} PASSED")

    print(f"Python version : {sys.version.split()[0]} ({platform.platform()})")
    print(f"Executable     : {Path(sys.executable).name}")
    print(f"RNG method     : random.Random({seed}).gauss(0, 1) [MT19937], draws={draws}")
    print("RNG sample     :", ", ".join(f"{v:.8f}" for v in sample_vals))
    print("Cross-lang note: 跨語言同種子不保證同序列（R 與 Python 需透過資料快照交接）。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
