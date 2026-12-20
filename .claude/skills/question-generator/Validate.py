import json
import math
import sys
from pathlib import Path

TEXT = "id who measure unit claim".split()
REQUIRED = set(TEXT + "dec test h1 alpha mu0 n xbar sigma s".split())


def finite(x):
    return type(x) in (int, float) and abs(x) <= sys.float_info.max


def validate(questions):
    if not isinstance(questions, list) or not questions:
        return ["題庫必須為非空陣列"]
    errors = []
    seen = set()
    for i, q in enumerate(questions, 1):
        def error(message):
            errors.append(f"第 {i} 題：{message}")

        if not isinstance(q, dict):
            error("必須為物件")
            continue
        extra = q.keys() - REQUIRED - {"rumor_type"}
        if extra:
            error(f"不能包含答案欄位或未知欄位 {sorted(extra)}")
        if missing := REQUIRED - q.keys():
            error(f"缺少欄位 {sorted(missing)}")
            continue
        for key in TEXT + (["rumor_type"] if "rumor_type" in q else []):
            if not isinstance(q[key], str) or not q[key].strip():
                error(f"{key} 須為非空字串")
        if isinstance(q["id"], str):
            if q["id"].strip() in seen:
                error("重複 ID")
            seen.add(q["id"].strip())
        if type(q["dec"]) is not int or q["dec"] < 0:
            error("dec 須為非負整數")
        for key, choices in [("test", ("z", "t")), ("h1", ("gt", "lt", "ne")),
                             ("alpha", (0.1, 0.05, 0.01))]:
            if q[key] not in choices:
                error(f"{key} 必須為 {choices}")
        sd, unused = ("sigma", "s") if q["test"] == "z" else ("s", "sigma")
        if q[unused] is not None:
            error(f"{unused} 必須為 null")
        n = q["n"]
        if type(n) is not int or not 4 <= n <= 200:
            error("n 必須為 4–200 整數")
            continue
        if not all(finite(q[k]) for k in ("mu0", "xbar", sd)) or q[sd] <= 0:
            error(f"mu0、xbar 必須有限且 {sd} 必須為有限正數")
            continue
        delta = q["xbar"] - q["mu0"]
        if not delta:
            error("xbar 不可等於 mu0")
        if (q["h1"] == "gt" and delta < 0) or (q["h1"] == "lt" and delta > 0):
            error("xbar 方向與 h1 不符")
        se = q[sd] / math.sqrt(n)
        if not se or not finite(delta) or abs(delta / se) > 3.3 + 1e-12:
            error("SE 無效或 |stat| 超過 3.3")
    return errors


def main():
    try:
        errors = validate(json.loads(Path("data/questions.json").read_text(encoding="utf-8")))
    except (OSError, ValueError) as exc:
        errors = [f"questions.json: {exc}"]
    for message in errors:
        print(message, file=sys.stderr)
    return int(bool(errors))


if __name__ == "__main__":
    sys.exit(main())
