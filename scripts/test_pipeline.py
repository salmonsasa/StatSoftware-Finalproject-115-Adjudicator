"""Independent verification & boundary test suite for the Adjudicator pipeline.

Run from the repository root:
    .venv/bin/python scripts/test_pipeline.py
"""

from __future__ import annotations

import json
import math
import re
import shutil
from itertools import product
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
    bundle = json.loads(COMPUTED_PATH.read_text(encoding="utf-8"))
    computed, tables = bundle["questions"], bundle["tables"]
    assert tables["z"][16][4:6] == [.9495, .9505]
    for i, value in enumerate(sum(tables["z"], [])):
        assert value == round(norm_cdf(i/100), 4)
    assert tables["t"][9][5:7] == [1.812, 2.228]
    for df in (3, 10, 199):
        for c, value in zip(tables["columns"], tables["t"][df-1]):
            assert student_t_cdf(value-.00051,df) <= c <= student_t_cdf(value+.00051,df)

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

        assert math.isclose(q["cumulative"], 1-alpha/(2 if h1=="ne" else 1))
        # Verify pdf_curve
        pc = q["pdf_curve"]
        pts = pc["points"]
        assert len(pts) == 161, f"{qid}: expected 161 pdf points, got {len(pts)}"
        assert len(q["crit_cutoffs"]) == len(expected_cutoffs)
        for got_c, exp_c in zip(q["crit_cutoffs"], expected_cutoffs):
            assert abs(got_c - exp_c) <= TOLERANCE
        assert abs(pc["stat"] - stat) <= TOLERANCE
        for pt in (pts[0], pts[len(pts) // 2], pts[-1]):
            assert abs(pt["y"] - pdf(float(pt["x"]))) <= TOLERANCE

    return len(computed)


# ---------------------------------------------------------------------------
# 2. Boundary & failure tests for Validate.py (non-destructive temp runs)
# ---------------------------------------------------------------------------

def verify_validate_py():
    sys.path.insert(0, str(VALIDATE_PATH.resolve().parent))
    from Validate import validate
    bank = json.loads(QUESTIONS_PATH.read_text())
    base = dict(bank[0], mu0=0, n=4, sigma=2, xbar=-3.3)
    base.pop("rumor_type", None)
    with tempfile.TemporaryDirectory() as temp:
        root = Path(temp)
        for path in [QUESTIONS_PATH, COMPUTED_PATH, CONCEPT_PATH, VALIDATE_PATH,
                     Path("scripts/build_game.py"), Path("Compute.R"), Path("src/gate.jpg"), Path("src/tiles.jpg"), Path("src/game_template.html")]:
            (root/path).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(path, root/path)
        source = root/QUESTIONS_PATH

        def run(*args):
            return subprocess.run(args, cwd=root, capture_output=True, text=True)

        def check(payload, valid=False):
            source.write_text(json.dumps(payload))
            errors = validate(payload)
            result = run(sys.executable, VALIDATE_PATH)
            assert bool(errors) != valid and result.returncode == int(not valid), payload
            assert result.stderr.splitlines() == errors

        check(bank, True)
        check([base], True)
        check([dict(base, test="t", s=20, sigma=None, n=200, h1="gt", xbar=1)], True)
        check([dict(base, h1="ne")], True)
        for bad in [[], {}, [None], [base, base], [{}]]:
            check(bad)
        for changes in [dict(n=v) for v in (3, 201, 4.2, True)] + [
            dict(xbar=v) for v in (0, 1, -3.30001, float("inf"), float("nan"))] + [
            dict(s=1), dict(sigma=False), dict(p=0), dict(claim=" "), dict(alpha=.02),
            dict(test="bad"), dict(h1="bad"), dict(test="t", sigma=None, s=1)]:
            check([dict(base, **changes)])
        source.write_text("{")
        assert run(sys.executable, VALIDATE_PATH).returncode == 1
        build = [sys.executable, "scripts/build_game.py"]
        output = root/INDEX_HTML_PATH
        output.write_text("old")
        old = (root/COMPUTED_PATH).read_bytes()
        for value in (3.495, 3.50):
            source.write_text(json.dumps([dict(base, xbar=-value)]))
            result = run(*build, "--run-r")
            assert result.returncode == 1 and "3.3" in result.stderr and "Rscript" not in result.stdout
            if shutil.which("Rscript"):
                result = run("Rscript", "Compute.R")
                assert result.returncode and base["id"] in result.stderr and "3.3" in result.stderr, result.stderr
        source.write_text(json.dumps([dict(bank[0], claim="修改")] + bank[1:]))
        assert "--run-r" in run(*build).stderr
        assert output.read_text() == "old" and (root/COMPUTED_PATH).read_bytes() == old
        source.write_text(json.dumps(bank))
        assert not run(*build).returncode
        if shutil.which("Rscript"):
            result = run(*build, "--run-r")
            assert not result.returncode, result.stderr
            cases = [dict(base, id=str(i), n=df+1, alpha=a, h1=h, test=test,
                          sigma=math.sqrt(df+1) if test=="z" else None,
                          s=math.sqrt(df+1) if test=="t" else None,
                          xbar=1.96 if h=="gt" else -1.96)
                     for i,(df,a,h,test) in enumerate(product(
                         (3,10,199),(.1,.05,.01),("lt","gt","ne"),("t","z")))]
            for offset in (-1e-8, 1e-8):
                cases.append(dict(base, id=str(offset), h1="ne", xbar=-1.959963984540054+offset))
            source.write_text(json.dumps(cases))
            result = run(*build, "--run-r")
            assert not result.returncode, result.stderr
            for q in json.loads((root/COMPUTED_PATH).read_text())["questions"]:
                cdf = norm_cdf if q["test"]=="z" else lambda x: student_t_cdf(x,q["df"])
                assert abs(cdf(abs(q["crit"]))-q["cumulative"]) < 1e-6
                assert (q["decision"]=="reject") == (cdf(abs(q["stat"]))>q["cumulative"])
        else:
            print("[SKIP] Rscript")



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
    assert json.loads(re.search(r"const TABLES = (.*);", combined_script)[1]) == expected_q["tables"]
    assert embedded_q == expected_q["questions"]
    expected_q = expected_q["questions"]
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
