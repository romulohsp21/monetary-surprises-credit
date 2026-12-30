"""The project page builds from results/ and reports the same numbers."""
import json
import re
import subprocess
import sys
from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
PAGE = ROOT / "docs" / "index.html"
TABLES = ROOT / "results" / "tables"
sys.path.insert(0, str(ROOT / "site"))
import build_site  # noqa: E402


@pytest.fixture(scope="module")
def page():
    r = subprocess.run([sys.executable, str(ROOT / "site" / "build_site.py")], cwd=ROOT,
                       capture_output=True, text=True, timeout=120)
    assert r.returncode == 0, r.stderr
    assert PAGE.exists()
    html = PAGE.read_text(encoding="utf-8")
    m = re.search(r'<script type="application/json" id="data">(.*?)</script>', html, re.S)
    assert m, "embedded JSON block missing"
    return html, json.loads(m.group(1))


def test_build_is_reproducible(page):
    html, _ = page
    assert build_site.page(build_site.load()) == html


def test_style_is_the_shared_css(page):
    html, _ = page
    css = (ROOT / "site" / "style.css").read_text(encoding="utf-8")
    assert css in html
    shared = ROOT.parent / "_shared" / "site.css"
    if shared.exists():
        assert shared.read_text(encoding="utf-8") == css


def test_headline_numbers_match_results(page):
    html, data = page
    hm = pd.read_csv(TABLES / "headline_main.csv")
    perm = pd.read_csv(TABLES / "placebo_permutation.csv")

    def row(label, h):
        return hm[(hm.label == label) & (hm.h == h)].iloc[0]

    rate = row("Lending rate, total (p.p.)", 12)
    loans = row("New loans, households (real, %)", 24)
    fmt = build_site.fmt
    assert f'<div class="value">{fmt(rate.response_per_25bp, 2, True)} p.p.</div>' in html
    assert f'<div class="value">{fmt(loans.response_per_25bp, 1, True)}%</div>' in html
    assert fmt(rate.response_per_25bp, 2, True) == "+2,33"
    assert fmt(loans.response_per_25bp, 1, True) == "\u22128,7"
    lo, hi = (float(v) for v in rate.ci90.strip("[]").split(","))
    assert f"IC 90%: {fmt(lo)} a {fmt(hi)}" in html
    p = perm[(perm.label == loans.label) & (perm.h == 24)].perm_p.iloc[0]
    assert f"p de permutação {build_site.fp(p)}" in html

    # embedded JSON (main-spec impulse responses) = headline table
    for r in hm.itertuples():
        b = data["irf"]["main"][build_site.EN2CODE[r.label]]
        assert b["irf"][b["h"].index(r.h)] == pytest.approx(r.response_per_25bp, abs=1e-6)


def test_page_is_slim(page):
    html, _ = page
    assert html.count('<div class="kpi"') <= 3
    assert html.count('<div class="panel"') <= 3
    lim = html[html.index('id="limitacoes"'):html.index('id="como-ler"')]
    assert lim.count("<li>") <= 5
    assert "Placebo falha" in lim or "placebo falha" in lim.lower()
    assert "pré-tendência" in lim
    assert f"{build_site.GITHUB}#limitations" in lim
    met = html[html.index('id="metodologia"'):html.index('id="como-replicar"')]
    assert met.count("$$") // 2 <= 4
    refs = html[html.index('id="referencias"'):html.index("</section>", html.index('id="referencias"'))]
    assert 3 <= refs.count("<li>") <= 5
    assert "sugestiva, não conclusiva" in html
    # section order: dashboard -> Limitações -> Como ler -> Metodologia -> Como replicar -> Dados
    order = ["painel", "limitacoes", "como-ler", "metodologia", "como-replicar", "dados", "referencias"]
    pos = [html.index(f'<section id="{s}"') for s in order]
    assert pos == sorted(pos)
    assert "licença MIT" in html


def test_replication_steps_point_to_real_files(page):
    html, _ = page
    rep = html[html.index('id="como-replicar"'):html.index('id="dados"')]
    steps = re.findall(r"<li>", rep)
    assert 5 <= len(steps) <= 7
    files = set(re.findall(r"<code>((?:src|tests|site)/[\w/]+\.py)</code>", rep))
    assert {"src/data.py", "src/surprises.py", "src/panel.py", "src/lp.py", "src/analysis.py"} <= files
    for f in files | {"run_all.py"}:
        assert (ROOT / f).exists(), f


def test_irf_and_placebo_blocks_match_results(page):
    _, data = page
    irf = pd.read_csv(TABLES / "irf_all_specs.csv")
    for key, spec in [("main", "main"), ("r9", build_site.SPEC_R9), ("placebo", build_site.SPEC_PLACEBO)]:
        for code, b in data["irf"][key].items():
            src = irf[(irf.spec == (build_site.SPEC_AUX if code == "selic_avg" else spec)) & (irf.outcome == code)]
            src = src.sort_values("h")
            assert b["h"] == src.h.tolist()
            assert b["irf"] == pytest.approx(src.irf.tolist(), abs=1e-6)
            assert b["lo90"] == pytest.approx(src.lo90.tolist(), abs=1e-6)
            assert b["hi90"] == pytest.approx(src.hi90.tolist(), abs=1e-6)
    pl = pd.read_csv(TABLES / "placebo_lead12.csv")
    for r in pl.itertuples():
        got = [x for x in data["placebo"][build_site.EN2CODE[r.label]] if x["h"] == r.h][0]
        assert got["irf"] == pytest.approx(r.irf, abs=1e-6)
        assert got["excl"] == (r.lo90 > 0 or r.hi90 < 0)
    # the placebo fails for at least one outcome, and the page says so
    assert any(x["excl"] for rows in data["placebo"].values() for x in rows)


def test_surprise_series_matches_results(page):
    html, data = page
    s = pd.read_csv(TABLES / "copom_surprises.csv")
    assert len(data["surprises"]) == len(s) == 127
    assert sum(d["s"] != 0 for d in data["surprises"]) == (s.surprise != 0).sum() == 21
    assert [d["s"] for d in data["surprises"]] == pytest.approx(s.surprise.tolist())
    assert "Placebo falha" in html


def test_no_private_or_internal_mentions(page):
    html, _ = page
    assert "{{" not in html
