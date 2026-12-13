"""Independent verification & boundary test suite for the Adjudicator pipeline.

Run from the repository root:
    .venv/bin/python scripts/test_pipeline.py
"""

from __future__ import annotations

import json
import math
import re
import runpy
import subprocess
import sys
import tempfile
import time
from html.parser import HTMLParser
from pathlib import Path
from typing import Any

QUESTIONS_PATH = Path("data/questions.json")
COMPUTED_PATH = Path("data/computed_questions.json")
CONCEPT_PATH = Path("stats_concept_questions.json")
VALIDATE_PATH = Path(".claude/skills/question-generator/Validate.py")
INDEX_HTML_PATH = Path("index.html")

TOLERANCE = 1e-4


# ---------------------------------------------------------------------------
# Independent statistical math (Python stdlib only; no R / SciPy)
# ---------------------------------------------------------------------------

def norm_pdf(x: float) -> float:
    """Standard normal probability density function."""
    return math.exp(-0.5 * x * x) / math.sqrt(2.0 * math.pi)


def norm_cdf(x: float) -> float:
    """Exact standard normal CDF via math.erf."""
    return 0.5 * (1.0 + math.erf(x / math.sqrt(2.0)))


def student_t_pdf(x: float, df: int) -> float:
    """Student-t probability density function."""
    coeff = math.exp(
        math.lgamma((df + 1.0) / 2.0) - math.lgamma(df / 2.0)
    ) / math.sqrt(df * math.pi)
    return coeff * ((1.0 + (x * x) / df) ** (-(df + 1.0) / 2.0))


def student_t_cdf(x: float, df: int, steps: int = 2000) -> float:
    """Student-t CDF via composite Simpson's rule from 0 to |x|."""
    if x == 0.0:
        return 0.5
    ax = abs(x)
    n = steps if steps % 2 == 0 else steps + 1
    h = ax / n
    total = student_t_pdf(0.0, df) + student_t_pdf(ax, df)
    for i in range(1, n):
        xi = i * h
        total += (4.0 if i % 2 == 1 else 2.0) * student_t_pdf(xi, df)
    area = (h / 3.0) * total
    return 0.5 + area if x > 0.0 else 0.5 - area


def inverse_cdf(cdf_fn: Any, target_p: float, lo: float = -60.0, hi: float = 60.0) -> float:
    """Compute quantile via bisection to ~1e-12 precision."""
    for _ in range(100):
        mid = 0.5 * (lo + hi)
        if cdf_fn(mid) < target_p:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


# ---------------------------------------------------------------------------
# 1. Statistical cross-verification against data/computed_questions.json
# ---------------------------------------------------------------------------

def verify_computed_questions() -> int:
    """Cross-check every R calculation in data/computed_questions.json within 1e-4."""
    assert QUESTIONS_PATH.exists(), f"Missing {QUESTIONS_PATH}"
    assert COMPUTED_PATH.exists(), f"Missing {COMPUTED_PATH}"

    raw_questions = json.loads(QUESTIONS_PATH.read_text(encoding="utf-8"))
    computed = json.loads(COMPUTED_PATH.read_text(encoding="utf-8"))

    assert isinstance(computed, list) and len(computed) == len(raw_questions), (
        f"Question count mismatch: raw={len(raw_questions)} vs computed={len(computed)}"
    )
    assert len(computed) >= 1, "No computed questions found."

    for q in computed:
        qid = q["id"]
        test_type = q["test"]
        h1 = q["h1"]
        alpha = float(q["alpha"])
        mu0 = float(q["mu0"])
        n = int(q["n"])
        xbar = float(q["xbar"])
        sd = float(q["sigma"]) if test_type == "z" else float(q["s"])

        se = sd / math.sqrt(n)
        df = n - 1
        stat = (xbar - mu0) / se

        cdf = norm_cdf if test_type == "z" else (lambda x, d=df: student_t_cdf(x, d))
        pdf = norm_pdf if test_type == "z" else (lambda x, d=df: student_t_pdf(x, d))

        if h1 == "gt":
            crit = inverse_cdf(cdf, 1.0 - alpha)
            p_val = 1.0 - cdf(stat)
            decision = "reject" if stat > crit else "keep"
            expected_cutoffs = [crit]
        elif h1 == "lt":
            crit = inverse_cdf(cdf, alpha)
            p_val = cdf(stat)
            decision = "reject" if stat < crit else "keep"
            expected_cutoffs = [crit]
        elif h1 == "ne":
            crit = inverse_cdf(cdf, 1.0 - alpha / 2.0)
            p_val = 2.0 * (1.0 - cdf(abs(stat)))
            decision = "reject" if abs(stat) > crit else "keep"
            expected_cutoffs = [-crit, crit]
        else:
            raise AssertionError(f"{qid}: unexpected h1={h1!r}")

        assert q["df"] == df, f"{qid}: df={q['df']} != {df}"
        assert abs(q["se"] - se) <= TOLERANCE, f"{qid}: se diff {abs(q['se'] - se)}"
        assert abs(q["stat"] - stat) <= TOLERANCE, f"{qid}: stat diff {abs(q['stat'] - stat)}"
        assert abs(q["crit"] - crit) <= TOLERANCE, f"{qid}: crit diff {abs(q['crit'] - crit)}"
        assert abs(q["p"] - p_val) <= TOLERANCE, f"{qid}: p diff {abs(q['p'] - p_val)}"
        assert q["decision"] == decision, f"{qid}: decision={q['decision']} != {decision}"

        # Verify lookup_table
        lt = q["lookup_table"]
        assert lt["type"] == test_type, f"{qid}: lookup_table.type mismatch"
        assert lt["two_tailed"] == (h1 == "ne"), f"{qid}: lookup_table.two_tailed mismatch"

        if test_type == "z":
            mat = lt["upper_tail_matrix"]
            assert len(lt["row_labels"]) == 35 and len(lt["col_labels"]) == 10
            assert len(mat) == 35 and all(len(row) == 10 for row in mat)
            r_idx = lt["target_row_idx"]
            c_idx = lt["target_col_idx"]
            z_cell = round(r_idx * 0.1 + c_idx * 0.01, 2)
            assert abs(z_cell - lt["z_abs_rounded"]) <= 1e-9
            expected_cell = round(1.0 - norm_cdf(z_cell), 4)
            assert abs(mat[r_idx][c_idx] - expected_cell) <= TOLERANCE
            assert abs(lt["target_one_tail_p"] - mat[r_idx][c_idx]) <= 1e-9
            expected_tp = round(2.0 * mat[r_idx][c_idx], 4) if lt["two_tailed"] else mat[r_idx][c_idx]
            assert abs(lt["target_p"] - expected_tp) <= TOLERANCE
        else:
            assert lt["df"] == df
            targets = [row for row in lt["rows"] if row.get("is_target")]
            assert len(targets) == 1, f"{qid}: expected 1 target row, got {len(targets)}"
            tgt = targets[0]
            exp_one = round(1.0 - student_t_cdf(abs(stat), df), 4)
            exp_two = round(2.0 * (1.0 - student_t_cdf(abs(stat), df)), 4)
            assert abs(tgt["p_one_tail"] - exp_one) <= TOLERANCE
            assert abs(tgt["p_two_tail"] - exp_two) <= TOLERANCE
            expected_tp = exp_two if lt["two_tailed"] else exp_one
            assert abs(lt["target_p"] - expected_tp) <= TOLERANCE

        # Verify pdf_curve
        pc = q["pdf_curve"]
        pts = pc["points"]
        assert len(pts) == 161, f"{qid}: expected 161 pdf points, got {len(pts)}"
        assert len(pc["crit_cutoffs"]) == len(expected_cutoffs)
        for got_c, exp_c in zip(pc["crit_cutoffs"], expected_cutoffs):
            assert abs(got_c - exp_c) <= TOLERANCE
        assert abs(pc["stat"] - stat) <= TOLERANCE
        for pt in (pts[0], pts[len(pts) // 2], pts[-1]):
            assert abs(pt["y"] - pdf(float(pt["x"]))) <= TOLERANCE

    return len(computed)


# ---------------------------------------------------------------------------
# 2. Boundary & failure tests for Validate.py (non-destructive temp runs)
# ---------------------------------------------------------------------------

def run_validate_in_temp(payload: list[dict[str, Any]]) -> list[str]:
    """Run Validate.py against a temporary data/questions.json and return its errs list."""
    validate_abs = VALIDATE_PATH.resolve()
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_data = Path(tmpdir) / "data"
        tmp_data.mkdir(parents=True, exist_ok=True)
        (tmp_data / "questions.json").write_text(
            json.dumps(payload, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        runner = (
            "import json, runpy; "
            f"ns = runpy.run_path({str(validate_abs)!r}); "
            "print(json.dumps(ns.get('errs', []), ensure_ascii=False))"
        )
        proc = subprocess.run(
            [sys.executable, "-c", runner],
            cwd=tmpdir,
            check=True,
            text=True,
            capture_output=True,
        )
        return json.loads(proc.stdout.strip())


def verify_validate_py() -> None:
    """Test Validate.py on production questions plus normal, boundary, and failure cases."""
    assert VALIDATE_PATH.exists(), f"Missing {VALIDATE_PATH}"

    # Real workspace run
    ns = runpy.run_path(str(VALIDATE_PATH))
    assert ns.get("errs") == [], f"Workspace Validate.py reported errors: {ns.get('errs')}"

    base_valid = {
        "id": "T-VALID",
        "who": "測試咖啡店",
        "measure": "製作時間",
        "unit": "分鐘",
        "dec": 2,
        "test": "t",
        "h1": "lt",
        "alpha": 0.05,
        "mu0": 5.0,
        "n": 25,
        "xbar": 4.4,
        "sigma": None,
        "s": 1.2,
        "rumor_type": "unit_test",
    }

    # (a) Normal valid case
    errs_normal = run_validate_in_temp([base_valid])
    assert errs_normal == [], f"Expected normal case to pass, got {errs_normal}"

    # (b) Boundary n = 4
    boundary_n4 = {**base_valid, "id": "T-N4", "n": 4}
    errs_n4 = run_validate_in_temp([boundary_n4])
    assert errs_n4 == [], f"Expected boundary n=4 to pass, got {errs_n4}"

    # (c1) Failure: xbar == mu0
    bad_equal = {**base_valid, "id": "T-EQ", "xbar": 5.0}
    errs_eq = run_validate_in_temp([bad_equal])
    assert any("xbar 不可等於 mu0" in e for e in errs_eq), f"Missed xbar==mu0 error: {errs_eq}"

    # (c2) Failure: forbidden answer field 'p' included
    bad_ans = {**base_valid, "id": "T-ANS", "p": 0.012}
    errs_ans = run_validate_in_temp([bad_ans])
    assert any("不能包含答案欄位" in e and "'p'" in e for e in errs_ans), f"Missed answer-key error: {errs_ans}"

    # (c3) Failure: missing required field ('alpha')
    bad_missing = {k: v for k, v in base_valid.items() if k != "alpha"}
    errs_missing = run_validate_in_temp([bad_missing])
    assert any("缺少欄位" in e and "alpha" in e for e in errs_missing), f"Missed missing-field error: {errs_missing}"

    # (c4) Failure: non-positive sd and invalid h1/alpha
    bad_params = {**base_valid, "id": "T-PARAM", "test": "z", "sigma": 0, "h1": "bad", "alpha": 0.02}
    errs_params = run_validate_in_temp([bad_params])
    assert len(errs_params) == 3, f"Expected 3 param errors, got {errs_params}"


# ---------------------------------------------------------------------------
# 3. Verify self-contained index.html
# ---------------------------------------------------------------------------

class _IntegrityHTMLParser(HTMLParser):
    """Parse index.html to verify structure, embedded payloads, and zero external URLs."""

    def __init__(self) -> None:
        super().__init__()
        self.external_refs: list[str] = []
        self.script_texts: list[str] = []
        self.style_texts: list[str] = []
        self._in_script = False
        self._in_style = False
        self._buf: list[str] = []
        self.has_title = False
        self.has_maze_grid = False

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attr_dict = dict(attrs)
        if tag == "title":
            self.has_title = True
        if attr_dict.get("id") == "maze-grid":
            self.has_maze_grid = True
        for attr_name in ("src", "href"):
            val = attr_dict.get(attr_name)
            if val and re.match(r"^\s*https?://", val, re.IGNORECASE):
                self.external_refs.append(f"<{tag} {attr_name}={val!r}>")
        if tag == "script":
            self._in_script = True
            self._buf = []
        elif tag == "style":
            self._in_style = True
            self._buf = []

    def handle_endtag(self, tag: str) -> None:
        if tag == "script" and self._in_script:
            self.script_texts.append("".join(self._buf))
            self._in_script = False
            self._buf = []
        elif tag == "style" and self._in_style:
            self.style_texts.append("".join(self._buf))
            self._in_style = False
            self._buf = []

    def handle_data(self, data: str) -> None:
        if self._in_script or self._in_style:
            self._buf.append(data)


def verify_index_html() -> tuple[int, int]:
    """Check index.html validity, embedded datasets, and strict offline self-containment."""
    assert INDEX_HTML_PATH.exists(), f"Missing {INDEX_HTML_PATH}"
    html = INDEX_HTML_PATH.read_text(encoding="utf-8")

    parser = _IntegrityHTMLParser()
    parser.feed(html)
    parser.close()

    assert parser.has_title, "index.html missing <title>"
    assert parser.has_maze_grid, "index.html missing #maze-grid"
    assert not parser.external_refs, f"External dependencies found: {parser.external_refs}"
    assert not re.search(r"https?://", html, re.IGNORECASE), (
        "Unexpected http:// or https:// reference found in index.html"
    )

    combined_script = "\n".join(parser.script_texts)
    assert "/*__QUESTIONS_DATA__*/" not in combined_script, "Unreplaced QUESTIONS_DATA placeholder"
    assert "/*__CONCEPT_QUESTIONS_DATA__*/" not in combined_script, "Unreplaced CONCEPT_QUESTIONS_DATA placeholder"

    m_q = re.search(r"const\s+QUESTIONS_DATA\s*=\s*(\[.*?\]);\s*$", combined_script, re.MULTILINE)
    assert m_q, "Could not locate embedded QUESTIONS_DATA in index.html"
    embedded_q = json.loads(m_q.group(1).replace("<\\/", "</"))

    m_c = re.search(r"const\s+CONCEPT_QUESTIONS_DATA\s*=\s*(\{.*?\});\s*$", combined_script, re.MULTILINE)
    assert m_c, "Could not locate embedded CONCEPT_QUESTIONS_DATA in index.html"
    embedded_c = json.loads(m_c.group(1).replace("<\\/", "</"))

    expected_q = json.loads(COMPUTED_PATH.read_text(encoding="utf-8"))
    expected_c = json.loads(CONCEPT_PATH.read_text(encoding="utf-8"))

    assert [q["id"] for q in embedded_q] == [q["id"] for q in expected_q], "Embedded QUESTIONS_DATA ID mismatch"
    assert embedded_c["total"] == 50 and len(embedded_c["questions"]) == 50, (
        f"Expected 50 concept questions, got total={embedded_c.get('total')}, len={len(embedded_c.get('questions', []))}"
    )
    assert len(embedded_c["questions"]) == len(expected_c["questions"])

    return len(embedded_q), len(embedded_c["questions"])


def main() -> int:
    t0 = time.perf_counter()
    n_computed = verify_computed_questions()
    verify_validate_py()
    n_embedded_q, n_concept = verify_index_html()
    elapsed = time.perf_counter() - t0

    print(f"[PASS] Statistical cross-verification: {n_computed}/{n_computed} questions match R within {TOLERANCE}")
    print("[PASS] Validate.py boundary & failure tests: workspace, normal, n=4, xbar==mu0, answer key, missing field, bad params")
    print(f"[PASS] index.html verification: {n_embedded_q} hypothesis scenarios + {n_concept} concept questions, 0 external URLs")
    print(f"All pipeline checks passed in {elapsed:.3f}s.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
