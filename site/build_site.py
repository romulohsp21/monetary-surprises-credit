"""Build the GitHub Pages project page (docs/index.html) from results/ only.

Usage:
    python site/build_site.py

Reads the CSV tables in results/tables/, embeds the numbers the page needs as JSON,
inlines site/style.css and writes one self-contained docs/index.html. Re-running it
reproduces the page byte for byte as long as results/ does not change. Standard
library + pandas only; no network access at build time (KaTeX and the web fonts are
loaded by the browser from a CDN when the page is viewed).
"""
from __future__ import annotations

import datetime as dt
import html
import json
from pathlib import Path

import pandas as pd

AUTHOR = "Rômulo Henrique Sabino Pereira"
REPO = "monetary-surprises-credit"
GITHUB = f"https://github.com/romulohsp21/{REPO}"
PAGE_URL = f"https://romulohsp21.github.io/{REPO}/"
# Date the raw BCB data were downloaded (recorded in README.md / paper.md).
ACCESS_DATE = "29/12/2026"

ROOT = Path(__file__).resolve().parents[1]
TABLES = ROOT / "results" / "tables"
CSS = Path(__file__).resolve().parent / "style.css"
OUT = ROOT / "docs" / "index.html"

# Outcome codes used in results/tables/irf_all_specs.csv, with pt-BR labels.
OUTCOMES = [
    # code, pt-BR label, unit, group, English label used in the other tables
    ("rate_total", "Taxa de juros dos novos empréstimos, total", "p.p.", "Taxa de juros", "Lending rate, total (p.p.)"),
    ("rate_pf", "Taxa de juros, famílias (PF)", "p.p.", "Taxa de juros", "Lending rate, households (p.p.)"),
    ("rate_pj", "Taxa de juros, empresas (PJ)", "p.p.", "Taxa de juros", "Lending rate, firms (p.p.)"),
    ("lconc_total", "Concessões reais, total", "%", "Novos empréstimos (concessões)", "New loans, total (real, % = 100 x log)"),
    ("lconc_pf", "Concessões reais, famílias (PF)", "%", "Novos empréstimos (concessões)", "New loans, households (real, %)"),
    ("lconc_pj", "Concessões reais, empresas (PJ)", "%", "Novos empréstimos (concessões)", "New loans, firms (real, %)"),
    ("delinq_total", "Inadimplência 90+ dias, total", "p.p.", "Inadimplência", "Delinquency 90+ days, total (p.p.)"),
    ("delinq_pf", "Inadimplência 90+ dias, famílias (PF)", "p.p.", "Inadimplência", "Delinquency 90+ days, households (p.p.)"),
    ("delinq_pj", "Inadimplência 90+ dias, empresas (PJ)", "p.p.", "Inadimplência", "Delinquency 90+ days, firms (p.p.)"),
]
EN2CODE = {o[4]: o[0] for o in OUTCOMES}
CODE = {o[0]: o for o in OUTCOMES}

SPEC_MAIN = "main"
SPEC_R9 = "R9 post hoc: + 12m pre-trend controls"
SPEC_PLACEBO = "R5a placebo: surprise 12m ahead"


# ---------------------------------------------------------------- formatting helpers
def fmt(x: float, d: int = 2, sign: bool = False) -> str:
    """pt-BR number: comma decimal, dot thousands, true minus sign; '+' if sign."""
    r = round(float(x), d)
    if r == 0:
        r = 0.0
    s = f"{abs(r):,.{d}f}".replace(",", "X").replace(".", ",").replace("X", ".")
    if r < 0:
        return "\u2212" + s
    return ("+" + s) if (sign and r > 0) else s


def fp(p: float) -> str:
    return "< 0,001" if p < 0.001 else fmt(p, 3 if p < 0.01 else 2)


def ci(lo: float, hi: float, d: int = 2) -> str:
    return f"{fmt(lo, d)} a {fmt(hi, d)}"


def rnd(series, d: int = 6) -> list:
    return [None if pd.isna(v) else round(float(v), d) for v in series]


def esc(s: str) -> str:
    return html.escape(s, quote=True)


# ---------------------------------------------------------------- data
def load() -> dict:
    t = {name: pd.read_csv(TABLES / f"{name}.csv") for name in [
        "copom_surprises", "irf_all_specs", "headline_main", "placebo_lead12",
        "placebo_permutation", "aux_selic_response",
    ]}
    for name in ["headline_main", "placebo_lead12", "placebo_permutation"]:
        unknown = set(t[name]["label"]) - set(EN2CODE)
        assert not unknown, f"unmapped labels in {name}: {unknown}"
    return t


def irf_block(df: pd.DataFrame) -> dict:
    df = df.sort_values("h")
    return {
        "h": [int(v) for v in df["h"]], "irf": rnd(df["irf"]),
        "lo90": rnd(df["lo90"]), "hi90": rnd(df["hi90"]),
        "p": rnd(df["pval"]), "nz": [int(v) for v in df["n_nonzero"]],
    }


def build_data(t: dict) -> dict:
    irf = t["irf_all_specs"]
    blocks: dict = {"main": {}, "r9": {}, "placebo": {}}
    for code, *_ in OUTCOMES:
        for key, spec in [("main", SPEC_MAIN), ("r9", SPEC_R9), ("placebo", SPEC_PLACEBO)]:
            sub = irf[(irf["spec"] == spec) & (irf["outcome"] == code)]
            assert len(sub), (spec, code)
            blocks[key][code] = irf_block(sub)

    s = t["copom_surprises"]
    surprises = [{
        "d": r.decision_date, "r": r.reuniao, "q": r.survey_date,
        "e": round(float(r.expected), 4), "t": round(float(r.target), 4),
        "s": round(float(r.surprise), 4), "main": r.decision_date <= "2024-12-31",
    } for r in s.itertuples()]

    placebo = {}
    for r in t["placebo_lead12"].itertuples():
        placebo.setdefault(EN2CODE[r.label], []).append({
            "h": int(r.h), "irf": round(r.irf, 6), "excl": bool(r.lo90 > 0 or r.hi90 < 0)})

    nz = s[s["surprise"] != 0]
    return {
        "outcomes": [{"code": c, "label": lab, "unit": u, "group": g} for c, lab, u, g, _ in OUTCOMES],
        "surprises": surprises,
        "irf": blocks,
        "placebo": placebo,
        "meta": {
            "meetings": int(len(s)), "nonzero": int(len(nz)),
            "nonzero_main": int((nz["decision_date"] <= "2024-12-31").sum()),
        },
    }


# ---------------------------------------------------------------- page pieces
def kpis(t: dict, data: dict) -> tuple[str, list[dict]]:
    hm = t["headline_main"]
    perm = t["placebo_permutation"]
    irf = t["irf_all_specs"]

    def row(code, hh):
        return hm[(hm.label == CODE[code][4]) & (hm.h == hh)].iloc[0]

    def ci90(r):  # column ci90 is a string "[lo, hi]"
        lo, hi = (float(v) for v in r.ci90.strip("[]").split(","))
        return lo, hi

    rate, loans = row("rate_total", 12), row("lconc_pf", 24)
    r9 = irf[(irf["spec"] == SPEC_R9) & (irf["outcome"] == "rate_total") & (irf["h"] == 12)].iloc[0]
    loans_perm = perm[(perm.label == loans.label) & (perm.h == 24)].perm_p.iloc[0]
    # Non-zero surprises actually used, over every horizon of the 9 main outcomes.
    nz = {n for c, *_ in OUTCOMES for n in data["irf"]["main"][c]["nz"]}
    used = f"{min(nz)}\u2013{max(nz)}"
    m = data["meta"]
    items = [
        {"id": "kpi-rate", "label": "Taxa dos novos empréstimos, 12 meses",
         "value": f"{fmt(rate.response_per_25bp, 2, True)} p.p.",
         "note": f"IC 90%: {ci(*ci90(rate))}. Com controles de pré-tendência: {fmt(r9.irf, 2, True)} p.p."},
        {"id": "kpi-loans", "label": "Concessões às famílias, 24 meses",
         "value": f"{fmt(loans.response_per_25bp, 1, True)}%",
         "note": f"IC 90%: {ci(*ci90(loans), 1)}; p de permutação {fp(loans_perm)}. Nada detectável no primeiro ano."},
        {"id": "kpi-events", "label": "Surpresas usáveis",
         "value": used,
         "note": f"de {m['meetings']} reuniões do Copom ({m['nonzero']} não nulas, {m['nonzero_main']} até dez/2024)."},
    ]
    out = "\n".join(
        f'<div class="kpi" id="{k["id"]}"><div class="label">{esc(k["label"])}</div>'
        f'<div class="value">{esc(k["value"])}</div><div class="note">{esc(k["note"])}</div></div>'
        for k in items)
    return out, items


def facts(t: dict, data: dict) -> dict:
    """Numbers quoted in the prose, all computed from results/."""
    irf = t["irf_all_specs"]
    hm = t["headline_main"].set_index(["label", "h"])
    perm = t["placebo_permutation"].set_index(["label", "h"])
    pl = {(EN2CODE[r.label], int(r.h)): r for r in t["placebo_lead12"].itertuples()}

    def spec_row(spec, code, h):
        return irf[(irf["spec"] == spec) & (irf["outcome"] == code) & (irf["h"] == h)].iloc[0]

    r9_rate = irf[(irf["spec"] == SPEC_R9) & (irf["outcome"] == "rate_total") & (irf["h"] >= 3)]
    incl = int(((r9_rate["lo90"] <= 0) & (r9_rate["hi90"] >= 0)).sum())
    mde_loans = [hm.loc[(CODE[c][4], 12), "MDE_80pct_power"] for c in ("lconc_total", "lconc_pf", "lconc_pj")]
    ratio = [perm.loc[(CODE[c][4], 24), "perm_sd"] / hm.loc[(CODE[c][4], 24), "se"]
             for c in ("delinq_total", "delinq_pf", "delinq_pj")]
    fails = [c for c, rows in data["placebo"].items() if any(r["excl"] for r in rows)]
    passes = [c for c, *_ in OUTCOMES if c not in fails]
    return {
        "rate3": spec_row(SPEC_MAIN, "rate_total", 3), "rate12": spec_row(SPEC_MAIN, "rate_total", 12),
        "r9rate12": spec_row(SPEC_R9, "rate_total", 12), "r9_incl": incl, "r9_n": len(r9_rate),
        "loanspf24": spec_row(SPEC_MAIN, "lconc_pf", 24),
        "pl_del11": pl[("delinq_total", 11)],
        "mde_lo": min(mde_loans), "mde_hi": max(mde_loans),
        "ratio_lo": min(ratio), "ratio_hi": max(ratio),
        "aux12": t["aux_selic_response"].set_index("h").loc[12],
        "fails": fails, "passes": passes,
    }


def page(t: dict) -> str:
    data = build_data(t)
    kpi_html, kpi_items = kpis(t, data)
    f = facts(t, data)
    updated = dt.date.fromtimestamp(max(p.stat().st_mtime for p in TABLES.glob("*.csv"))).strftime("%d/%m/%Y")
    m = data["meta"]
    sizes = pd.Series([d["s"] for d in data["surprises"] if d["s"] != 0]).round(2).value_counts()
    sizes_txt = ", ".join(f"{int(n)} de {fmt(v * 100, 0, True)} p.b." for v, n in sorted(sizes.items(), key=lambda kv: -kv[0]))
    short = {"rate_total": "taxa total", "rate_pf": "taxa PF", "rate_pj": "taxa PJ",
             "lconc_total": "concessões totais", "lconc_pf": "concessões PF", "lconc_pj": "concessões PJ",
             "delinq_total": "inadimplência total", "delinq_pf": "inadimplência PF", "delinq_pj": "inadimplência PJ"}
    passes_txt = " e ".join(short[c] for c in f["passes"])

    R = {
        "{{CSS}}": CSS.read_text(encoding="utf-8"),
        "{{DATA}}": json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/"),
        "{{AUTHOR}}": esc(AUTHOR), "{{UPDATED}}": updated, "{{GITHUB}}": GITHUB, "{{ACCESS}}": ACCESS_DATE,
        "{{KPIS}}": kpi_html,
        "{{N_MEET}}": str(m["meetings"]), "{{N_NZ}}": str(m["nonzero"]), "{{N_NZ_MAIN}}": str(m["nonzero_main"]),
        "{{USED}}": kpi_items[2]["value"], "{{SIZES}}": sizes_txt,
        "{{RATE3}}": fmt(f["rate3"].irf, 1, True), "{{RATE12}}": fmt(f["rate12"].irf, 2, True),
        "{{RATE12_CI}}": ci(f["rate12"].lo90, f["rate12"].hi90),
        "{{AUX12}}": fmt(f["aux12"].irf, 2, True),
        "{{R9RATE12}}": fmt(f["r9rate12"].irf, 2, True), "{{R9RATE12_CI}}": ci(f["r9rate12"].lo90, f["r9rate12"].hi90),
        "{{R9_INCL}}": str(f["r9_incl"]), "{{R9_N}}": str(f["r9_n"]),
        "{{LOANSPF24_ABS}}": fmt(abs(f["loanspf24"].irf), 1),
        "{{PL_DEL11}}": fmt(f["pl_del11"].irf, 2, True), "{{PL_DEL11_CI}}": ci(f["pl_del11"].lo90, f["pl_del11"].hi90),
        "{{PASSES}}": esc(passes_txt), "{{N_FAILS}}": str(len(f["fails"])),
        "{{MDE_LO}}": fmt(f["mde_lo"], 1), "{{MDE_HI}}": fmt(f["mde_hi"], 1),
        "{{RATIO_LO}}": fmt(f["ratio_lo"], 1), "{{RATIO_HI}}": fmt(f["ratio_hi"], 1),
    }
    out = TEMPLATE
    for k, v in R.items():
        out = out.replace(k, v)
    assert "{{" not in out, out[out.index("{{"):out.index("{{") + 40]
    return out


def main() -> Path:
    t = load()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(page(t), encoding="utf-8", newline="\n")
    (OUT.parent / ".nojekyll").touch()
    print(f"wrote {OUT.relative_to(ROOT)} ({OUT.stat().st_size / 1024:.0f} KB)")
    return OUT


# ---------------------------------------------------------------- template
TEMPLATE = r"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Surpresas do Copom e o crédito</title>
<meta name="description" content="Surpresas de política monetária do Copom, medidas com o Focus, e a resposta das taxas, concessões e inadimplência do crédito bancário no Brasil, 2011–2024.">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400&family=IBM+Plex+Sans:wght@400;500;600&family=Source+Serif+4:wght@600;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.css" crossorigin="anonymous">
<script defer src="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.js" crossorigin="anonymous"></script>
<script defer src="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/contrib/auto-render.min.js" crossorigin="anonymous"
  onload="renderMathInElement(document.body,{delimiters:[{left:'$$',right:'$$',display:true},{left:'\\(',right:'\\)',display:false}],throwOnError:false})"></script>
<style>
{{CSS}}
</style>
<style>
/* Chart-only styles for this page (the shared style.css stays untouched). */
.viz { --s1: #257de0; --s2: #f47230; --pos: #ec4647; --neg: #257de0; }
@media (prefers-color-scheme: dark) { .viz { --s1: #338ced; --s2: #e76624; --pos: #eb6263; --neg: #338ced; } }
.chart-wrap { position: relative; }
.chart svg { display: block; touch-action: pan-y; }
.chart svg text { font-family: var(--sans); font-size: 12px; fill: var(--ink-3); font-variant-numeric: tabular-nums; }
.chart svg text.ttl { fill: var(--ink-2); }
.grid { stroke: var(--rule); stroke-width: 1; }
.axis { stroke: var(--ink-3); stroke-width: 1; opacity: .6; }
.zero { stroke: var(--ink-2); stroke-width: 1; }
.guide { stroke: var(--ink-3); stroke-width: 1; stroke-dasharray: 3 3; }
.shade { fill: var(--ink-3); opacity: .10; }
.l1 { fill: none; stroke: var(--s1); stroke-width: 2; stroke-linejoin: round; stroke-linecap: round; }
.l2 { fill: none; stroke: var(--s2); stroke-width: 2; stroke-linejoin: round; stroke-linecap: round; }
.lcmp { fill: none; stroke: var(--ink-3); stroke-width: 1.5; stroke-dasharray: 5 4; }
.band1 { fill: var(--s1); opacity: .18; }
.band2 { fill: var(--s2); opacity: .20; }
.bpos { fill: var(--pos); }
.bneg { fill: var(--neg); }
.zdot { fill: var(--ink-3); opacity: .55; }
.mk1 { fill: var(--s1); stroke: var(--surface); stroke-width: 2; }
.mk2 { fill: var(--s2); stroke: var(--surface); stroke-width: 2; }
.hit { fill: transparent; cursor: crosshair; }
.hl { stroke: var(--ink); stroke-width: 1.5; fill: none; }
.tip { position: absolute; top: 0; left: 0; display: none; pointer-events: none; z-index: 5; min-width: 170px; max-width: 260px;
  background: var(--surface); color: var(--ink); border: 1px solid var(--rule); border-radius: 8px; padding: 8px 10px;
  font-size: 13px; line-height: 1.45; box-shadow: 0 6px 18px rgba(0,0,0,.14); font-variant-numeric: tabular-nums; }
.tip b { font-weight: 600; }
.tip .muted { color: var(--ink-3); }
.legend { display: flex; flex-wrap: wrap; gap: 6px 18px; font-size: 13px; color: var(--ink-2); margin: 0 0 8px; }
.legend span { display: inline-flex; align-items: center; gap: 7px; }
.sw { display: inline-block; width: 18px; height: 3px; border-radius: 2px; }
.sw.box { height: 10px; width: 12px; border-radius: 2px; }
.sw.dash { height: 0; border-top: 2px dashed var(--ink-3); border-radius: 0; }
.readout { font-size: 14px; color: var(--ink-2); font-variant-numeric: tabular-nums; margin: 10px 0 0; max-width: none; }
.seg button:focus-visible, select:focus-visible { outline: 2px solid var(--accent); outline-offset: 2px; }
select { max-width: 100%; }
.controls label { max-width: 100%; }
.panel-head { display: flex; gap: 10px; align-items: center; flex-wrap: wrap; }
.status-line { font-size: 14px; color: var(--ink-2); margin: 0 0 10px; display: flex; gap: 10px; align-items: center; flex-wrap: wrap; }
.callout.warn ul { margin: 8px 0 4px; padding-left: 22px; }
.callout.warn li { color: var(--ink); margin: 6px 0; max-width: 74ch; }
ol.steps li { margin: 8px 0; }
.ref li { margin: 6px 0; font-size: 15px; }
</style>
</head>
<body>
<main class="viz">
<header class="page">
  <div class="kicker">Política monetária · Crédito</div>
  <h1>Surpresas do Copom e o crédito</h1>
  <p class="lede">Quando o Copom decide algo que o mercado não esperava, o que acontece com o crédito bancário no Brasil (2011–2024)?
    As taxas dos novos empréstimos sobem rápido, as concessões às famílias só caem no segundo ano e a inadimplência não mostra
    resposta causal, mas a evidência é sugestiva, não conclusiva: são só {{USED}} surpresas usáveis, um placebo falha e a
    resposta das taxas cai quase à metade com controles de pré-tendência.</p>
  <div class="byline">
    <span>Por {{AUTHOR}}</span>
    <span>Atualizado em {{UPDATED}}</span>
    <a href="{{GITHUB}}">Código e metodologia no GitHub</a>
  </div>
  <nav class="toc" aria-label="Seções">
    <a href="#painel">Painel</a><a href="#limitacoes">Limitações</a><a href="#como-ler">Como ler</a>
    <a href="#metodologia">Metodologia</a><a href="#como-replicar">Como replicar</a><a href="#dados">Dados</a><a href="#referencias">Referências</a>
  </nav>
</header>

<section id="painel" aria-label="Painel">
<p class="panel-sub" style="margin:0">Respostas a uma surpresa de +25 pontos-base (p.b.) na meta Selic, amostra principal (desfechos até dez/2024).</p>
<div class="kpis">
{{KPIS}}
</div>

<div class="panel" id="p-surp">
  <p class="panel-title">1. As surpresas, reunião a reunião</p>
  <p class="panel-sub">{{N_MEET}} reuniões de mar/2011 a dez/2026; {{N_NZ}} surpreenderam o consenso Focus ({{SIZES}}).
    {{N_NZ_MAIN}} caem até dez/2024, e {{USED}} entram nas regressões por causa das defasagens.</p>
  <div class="legend" id="lg-surp"></div>
  <div class="chart-wrap"><div class="chart" id="c-surp"></div><div class="tip" role="status"></div></div>
  <p class="caption">Surpresa = meta decidida − mediana Focus para aquela reunião, na última pesquisa antes do primeiro dia da
    reunião. Passe o cursor sobre uma reunião. Fonte: BCB (Focus via Olinda; histórico do Copom).</p>
</div>

<div class="panel" id="p-irf">
  <p class="panel-title">2. Resposta do crédito a uma surpresa de +25 p.b.</p>
  <p class="panel-sub">Projeções locais mensais, h = 0 a 24 meses, banda de 90%. A linha tracejada é a outra especificação.</p>
  <div class="controls">
    <label for="sel-irf">Variável <select id="sel-irf"></select></label>
    <label>Especificação
      <span class="seg" role="group" aria-label="Especificação" id="seg-spec">
        <button type="button" data-v="main" aria-pressed="true">Especificação base</button>
        <button type="button" data-v="r9" aria-pressed="false">Com controles de pré-tendência</button>
      </span>
    </label>
  </div>
  <div class="legend" id="lg-irf"></div>
  <div class="chart-wrap"><div class="chart" id="c-irf"></div><div class="tip" role="status"></div></div>
  <p class="readout" id="ro-irf" aria-live="polite"></p>
  <p class="caption">Erros-padrão Newey–West, defasagem h + 1. "Com controles de pré-tendência" é uma variante post hoc,
    adicionada depois que o placebo falhou. Fonte: cálculos próprios com dados do BCB (SGS, Focus).</p>
</div>

<div class="panel" id="p-plac">
  <div class="panel-head"><p class="panel-title">3. Teste placebo: a surpresa de daqui a 12 meses</p><span class="badge warn">Placebo falha</span></div>
  <p class="panel-sub">Troca-se a surpresa de t pela de t + 12 e olha-se h ≤ 11, quando o desfecho termina antes do choque
    placebo. Se as surpresas fossem independentes do ciclo de crédito, a linha laranja ficaria em zero. Ela não fica em
    {{N_FAILS}} das 9 variáveis.</p>
  <div class="controls">
    <label for="sel-plac">Variável <select id="sel-plac"></select></label>
  </div>
  <p class="status-line" id="st-plac" aria-live="polite"></p>
  <div class="legend" id="lg-plac"></div>
  <div class="chart-wrap"><div class="chart" id="c-plac"></div><div class="tip" role="status"></div></div>
  <p class="caption">Bandas de 90%, Newey–West. Fonte: results/tables/placebo_lead12.csv e irf_all_specs.csv.</p>
</div>
</section>

<section id="limitacoes">
<h2>Limitações</h2>
<div class="callout warn">
  <p><strong>O sinal da resposta das taxas é robusto; o tamanho, não.</strong> Para concessões e inadimplência, a evidência é fraca.</p>
  <ul>
    <li><strong>O placebo falha.</strong> Surpresas futuras (t + 12) "explicam" movimentos anteriores a elas (inadimplência
      total: {{PL_DEL11}} p.p. em h = 11, IC 90% {{PL_DEL11_CI}}). Só passam: {{PASSES}}. As surpresas se concentram em viradas
      do ciclo, e a reversão à média depois de uma virada pode parecer efeito.</li>
    <li><strong>Sensível a pré-tendências.</strong> Com as variações dos 12 meses anteriores ao choque como controle (post hoc), a
      taxa total em 12 meses cai de {{RATE12}} para {{R9RATE12}} p.p. (IC 90% {{R9RATE12_CI}}); a banda inclui zero em
      {{R9_INCL}} dos {{R9_N}} horizontes de 3 a 24.</li>
    <li><strong>Poucos eventos, pouco poder.</strong> {{N_NZ}} surpresas não nulas, {{USED}} usáveis. O menor efeito detectável
      para concessões em 12 meses é {{MDE_LO}}%–{{MDE_HI}}%, e a dispersão por permutação da inadimplência em 24 meses é
      {{RATIO_LO}}–{{RATIO_HI}} vezes o erro-padrão HAC: a inferência HAC pode ser otimista.</li>
    <li><strong>A amostra termina em dez/2024.</strong> A Resolução CMN 4.966/2021, em vigor desde jan/2025, elevou
      mecanicamente a inadimplência medida (o BCB atribui cerca de 70% da alta do 1º semestre de 2025 à mudança).</li>
    <li><strong>Identificação pelo Focus.</strong> A mediana usa janelas de 30 dias, a surpresa pode carregar "efeito
      informação", e ela costuma abrir um ciclo: a Selic sobe {{AUX12}} p.p. em 12 meses depois de uma surpresa de +25 p.b.</li>
  </ul>
  <p>Lista completa (calendário mensal, comparações múltiplas, viés de LP, itens post hoc, replicação do BCB):
    <a href="{{GITHUB}}#limitations">README, seção Limitations</a>.</p>
</div>
</section>

<section id="como-ler">
<h2>Como ler</h2>
<p>No painel 2, cada ponto diz quanto a variável estaria acima (ou abaixo) do que estaria sem a surpresa, h meses depois de uma
  decisão 25 p.b. mais dura que o consenso; a faixa é o IC de 90%. Na especificação base, a taxa dos novos empréstimos sobe
  {{RATE3}} p.p. em três meses e {{RATE12}} p.p. em um ano (IC 90% {{RATE12_CI}}); as concessões às famílias caem
  {{LOANSPF24_ABS}}% em dois anos. Troque para "Com controles de pré-tendência" e veja o painel 3 para entender por que esses
  números são frágeis.</p>
</section>

<section id="metodologia">
<h2>Metodologia</h2>
<p>Desenho registrado em <a href="design.md">docs/design.md</a> antes da estimação; o que veio depois está marcado como post hoc.
  Texto completo em <a href="{{GITHUB}}/blob/main/paper/paper.md">paper/paper.md</a>.</p>
<p><strong>1. Surpresa.</strong> Meta decidida na reunião \(m\) menos a mediana Focus da última pesquisa antes do primeiro dia
  \(d_m\) da reunião; o choque mensal \(s_t\) soma as surpresas do mês (zero sem surpresa).</p>
$$s_m = i_m - \operatorname{mediana}\left(\mathbb{E}^{\text{Focus}}_{\tau}[\,i_m\,]\right), \qquad \tau = \max\{\text{pesquisa} < d_m\}$$
<p><strong>2. Projeção local</strong> (Jordà, 2005). Uma regressão por horizonte \(h = 0, \dots, 24\): a variação de \(y\) até
  \(t+h\) contra a surpresa, com 3 defasagens de controles (\(\Delta y\), \(\Delta\)Selic, IPCA, \(\Delta\log\)IBC-Br) e
  dummies de mês. A resposta reportada é \(0{,}25\,\beta_h\).</p>
$$y_{t+h} - y_{t-1} = \alpha_h + \beta_h s_t + \textstyle\sum_{l=1}^{3} \Gamma_l' x_{t-l} + \text{dummies de mês} + \varepsilon_{t+h}$$
<p><strong>3. Controles de pré-tendência</strong> (post hoc). Acrescenta as variações dos 12 meses antes do choque, para separar a
  resposta do ciclo que já estava em curso.</p>
$$\ldots + \kappa_h\,(y_{t-1} - y_{t-13}) + \lambda_h\,(i_{t-1} - i_{t-13})$$
<p><strong>4. Poder.</strong> Erros-padrão Newey–West com defasagem \(h+1\); o menor efeito detectável com 80% de poder num teste
  a 5% é:</p>
$$\text{MDE}_h = (1{,}96 + 0{,}84)\,\hat\sigma_h$$
<p>No placebo, \(s_t\) é trocado por \(s_{t+12}\) com \(h \le 11\): o coeficiente deveria ser zero. O repositório também replica,
  de forma aproximada, o box do BCB (RPM, mar/2026) sobre concessões; os detalhes estão no paper.</p>
</section>

<section id="como-replicar">
<h2>Como replicar</h2>
<ol class="steps">
  <li><strong>Ambiente.</strong> Python 3 e <code>pip install -r requirements.txt</code> (pandas, statsmodels, requests).</li>
  <li><strong>Dados</strong> — <code>src/config.py</code> lista os códigos SGS e as amostras; <code>src/data.py</code> baixa
    SGS, Focus (Olinda) e o histórico do Copom para <code>data/raw/</code>. Comando: <code>python -c "from src import data; data.download_all()"</code>.</li>
  <li><strong>Surpresas</strong> — <code>src/surprises.py</code>: casa cada reunião com a última pesquisa Focus anterior, calcula
    \(s_m\) e soma por mês. Confira com <code>python -m pytest tests/test_surprises.py</code> (inclui o teste de look-ahead).</li>
  <li><strong>Painel mensal</strong> — <code>src/panel.py</code>: Selic média, IPCA, IBC-Br, concessões deflacionadas
    (\(100\times\log\)) e as surpresas mensais num só DataFrame.</li>
  <li><strong>Estimador</strong> — <code>src/lp.py</code>: monta a regressão de cada horizonte (função <code>design</code>) e
    estima com Newey–West (<code>lp</code>). Teste com dados simulados: <code>python -m pytest tests/test_lp.py</code>.</li>
  <li><strong>Resultados</strong> — <code>src/analysis.py</code> roda a especificação base, o placebo t + 12, a permutação e os
    controles de pré-tendência e grava <code>results/tables/</code>. Tudo de uma vez: <code>python run_all.py</code> (~75 s).</li>
  <li><strong>Página e testes</strong> — <code>python site/build_site.py</code> reconstrói esta página a partir de
    <code>results/</code>; <code>python -m pytest -q</code> roda todos os testes.</li>
</ol>
<p>Tempo estimado: ~1 semana de estudo.</p>
</section>

<section id="dados">
<h2>Dados</h2>
<p>Todas as séries são públicas, do Banco Central do Brasil, acessadas em {{ACCESS}}. Nenhum resultado usa dados simulados.</p>
<ul>
  <li><strong>SGS</strong> (mar/2011–nov/2026, mensal): meta Selic 432, IPCA 433, IBC-Br 24364; taxas dos novos empréstimos
    20714/20715 (PJ)/20716 (PF); concessões 20631/20632 (PJ)/20633 (PF); inadimplência 90+ 21082/<strong>21083 = PJ</strong>/<strong>21084 = PF</strong>.</li>
  <li><strong>Focus</strong> (Olinda OData, <code>ExpectativasMercadoSelic</code>): mediana por reunião, janela de 30 dias, 2011–2026.</li>
  <li><strong>Histórico do Copom</strong> (API do site do BCB): data e meta decidida de cada reunião, mar/2011–dez/2026.</li>
</ul>
</section>

<section id="referencias">
<h2>Referências</h2>
<ul class="ref">
  <li>BANCO CENTRAL DO BRASIL, 2025. Impacto na taxa de inadimplência decorrente das novas regras de contabilização de instrumentos financeiros. Box, <em>Relatório de Política Monetária</em>, set/2025.</li>
  <li>BANCO CENTRAL DO BRASIL, 2026. Política monetária e o canal de crédito: resposta das concessões bancárias a mudanças na taxa Selic. Box, <em>Relatório de Política Monetária</em>, mar/2026.</li>
  <li>JORDÀ, Ò., 2005. Estimation and Inference of Impulse Responses by Local Projections. <em>American Economic Review</em>, 95(1).</li>
  <li>KUTTNER, K. N., 2001. Monetary Policy Surprises and Interest Rates. <em>Journal of Monetary Economics</em>, 47(3).</li>
  <li>NEWEY, W. K.; WEST, K. D., 1987. A Simple, Positive Semi-Definite, Heteroskedasticity and Autocorrelation Consistent Covariance Matrix. <em>Econometrica</em>, 55(3).</li>
</ul>
</section>

<footer class="page">
  <p>Todos os dados são públicos. Código sob licença MIT.</p>
  <p>Construído com assistência de IA (Claude); o autor definiu as perguntas e conduziu o trabalho.</p>
</footer>
</main>

<script type="application/json" id="data">{{DATA}}</script>
<script>
(function () {
'use strict';
var D = JSON.parse(document.getElementById('data').textContent);
var NS = 'http://www.w3.org/2000/svg';
var MES = ['jan','fev','mar','abr','mai','jun','jul','ago','set','out','nov','dez'];
var NF = {};
function nf(d) { return NF[d] || (NF[d] = new Intl.NumberFormat('pt-BR', {minimumFractionDigits: d, maximumFractionDigits: d})); }
function fmt(x, d, sign) {
  if (x === null || x === undefined || !isFinite(x)) return '–';
  if (d === undefined) d = 2;
  var r = Math.abs(x) < 0.5 * Math.pow(10, -d) ? 0 : x;
  var s = nf(d).format(Math.abs(r));
  if (r < 0) return '\u2212' + s;
  return (sign && r > 0 ? '+' : '') + s;
}
function fp(p) { if (p === null || p === undefined) return '–'; return p < 0.001 ? '< 0,001' : fmt(p, p < 0.01 ? 3 : 2); }
function fdate(iso) { var a = iso.split('-'); return (+a[2]) + '/' + MES[+a[1] - 1] + '/' + a[0]; }
function el(tag, attrs, parent, text) {
  var e = document.createElementNS(NS, tag);
  if (attrs) for (var k in attrs) e.setAttribute(k, attrs[k]);
  if (text !== undefined) e.textContent = text;
  if (parent) parent.appendChild(e);
  return e;
}
function lin(d0, d1, r0, r1) {
  var k = (r1 - r0) / ((d1 - d0) || 1);
  var f = function (v) { return r0 + (v - d0) * k; };
  f.inv = function (p) { return d0 + (p - r0) / k; };
  return f;
}
function ticks(lo, hi, n) {
  var raw = (hi - lo) / Math.max(1, n), mag = Math.pow(10, Math.floor(Math.log10(raw))), e = raw / mag;
  var step = (e >= 7.5 ? 10 : e >= 3.5 ? 5 : e >= 1.5 ? 2 : 1) * mag, out = [];
  for (var v = Math.floor(lo / step) * step; v <= hi + step * 1e-6; v += step) out.push(Math.abs(v) < step * 1e-6 ? 0 : +v.toFixed(10));
  if (out[out.length - 1] < hi - 1e-9) out.push(+(out[out.length - 1] + step).toFixed(10));
  return {t: out, step: step, dec: step >= 1 ? 0 : step >= 0.1 ? 1 : 2};
}
function linePath(xs, ys) {
  var s = '';
  for (var i = 0; i < xs.length; i++) { if (ys[i] === null) continue; s += (s ? 'L' : 'M') + xs[i].toFixed(1) + ',' + ys[i].toFixed(1); }
  return s;
}
function bandPath(xs, lo, hi) {
  var s = 'M' + xs[0].toFixed(1) + ',' + hi[0].toFixed(1), i;
  for (i = 1; i < xs.length; i++) s += 'L' + xs[i].toFixed(1) + ',' + hi[i].toFixed(1);
  for (i = xs.length - 1; i >= 0; i--) s += 'L' + xs[i].toFixed(1) + ',' + lo[i].toFixed(1);
  return s + 'Z';
}
function frame(box, height, m) {
  box.innerHTML = '';
  var W = Math.max(300, Math.floor(box.clientWidth || 640));
  var svg = el('svg', {viewBox: '0 0 ' + W + ' ' + height, width: W, height: height}, box);
  return {svg: svg, W: W, H: height, m: m, x0: m.l, x1: W - m.r, y0: height - m.b, y1: m.t};
}
function yGrid(f, y, tk, unit) {
  var g = el('g', {}, f.svg);
  tk.t.forEach(function (v) {
    var yy = y(v);
    el('line', {x1: f.x0, x2: f.x1, y1: yy, y2: yy, 'class': v === 0 ? 'zero' : 'grid'}, g);
    el('text', {x: f.x0 - 8, y: yy + 4, 'text-anchor': 'end'}, g, fmt(v, tk.dec));
  });
  if (unit) el('text', {x: f.x0 - 8, y: f.y1 - 10, 'text-anchor': 'end', 'class': 'ttl'}, g, unit);
}
function legend(id, items) {
  document.getElementById(id).innerHTML = items.map(function (it) {
    return '<span><i class="sw ' + (it.cls || '') + '" style="' + (it.style || '') + '"></i>' + it.label + '</span>';
  }).join('');
}
function hAxis(f, x, hs, every) {
  hs.forEach(function (h) {
    el('line', {x1: x(h), x2: x(h), y1: f.y0, y2: f.y0 + 4, 'class': 'axis'}, f.svg);
    if (h % every === 0) el('text', {x: x(h), y: f.y0 + 17, 'text-anchor': 'middle'}, f.svg, String(h));
  });
  el('text', {x: f.x1, y: f.y0 + 34, 'text-anchor': 'end', 'class': 'ttl'}, f.svg, 'meses após a surpresa (h)');
}
function tooltip(f, box, nearest, render) {
  var wrap = box.parentNode, tip = wrap.querySelector('.tip');
  var guide = el('line', {y1: f.y1, y2: f.y0, 'class': 'guide', visibility: 'hidden'}, f.svg);
  var marks = el('g', {}, f.svg);
  var hit = el('rect', {x: f.x0, y: f.y1, width: f.x1 - f.x0, height: f.y0 - f.y1, 'class': 'hit'}, f.svg);
  function move(ev) {
    var r = f.svg.getBoundingClientRect(), k = f.W / r.width;
    var hitInfo = nearest((ev.clientX - r.left) * k);
    if (!hitInfo) return hide();
    guide.setAttribute('x1', hitInfo.x); guide.setAttribute('x2', hitInfo.x); guide.setAttribute('visibility', 'visible');
    marks.innerHTML = '';
    (hitInfo.marks || []).forEach(function (mk) { el('circle', mk, marks); });
    tip.innerHTML = render(hitInfo);
    tip.style.display = 'block';
    var wr = wrap.getBoundingClientRect(), tw = tip.offsetWidth, th = tip.offsetHeight;
    var left = hitInfo.x / k + (r.left - wr.left) + 14;
    if (left + tw > wr.width) left = hitInfo.x / k + (r.left - wr.left) - tw - 14;
    left = Math.max(0, left);
    var top = Math.max(0, Math.min((ev.clientY - wr.top) - th / 2, wr.height - th));
    tip.style.left = left + 'px'; tip.style.top = top + 'px';
  }
  function hide() { tip.style.display = 'none'; guide.setAttribute('visibility', 'hidden'); marks.innerHTML = ''; }
  hit.addEventListener('pointermove', move);
  hit.addEventListener('pointerdown', move);
  hit.addEventListener('pointerleave', hide);
}
function onResize(box, draw) {
  var last = 0;
  if (window.ResizeObserver) new ResizeObserver(function () {
    var w = Math.floor(box.clientWidth); if (w && w !== last) { last = w; requestAnimationFrame(draw); }
  }).observe(box);
  else window.addEventListener('resize', draw);
}
var OUT = {}; D.outcomes.forEach(function (o) { OUT[o.code] = o; });
function U(o) { return o.unit === '%' ? '%' : ' ' + o.unit; }
function fillSelect(sel, value) {
  var groups = {};
  D.outcomes.forEach(function (o) { (groups[o.group] = groups[o.group] || []).push(o); });
  sel.innerHTML = Object.keys(groups).map(function (g) {
    return '<optgroup label="' + g + '">' + groups[g].map(function (o) {
      return '<option value="' + o.code + '"' + (o.code === value ? ' selected' : '') + '>' + o.label + '</option>';
    }).join('') + '</optgroup>';
  }).join('');
}
var tsMs = function (iso) { var a = iso.split('-'); return Date.UTC(+a[0], +a[1] - 1, +a[2]); };

/* ---------- panel 1: surprises ---------- */
var S = D.surprises;
function drawSurp() {
  var box = document.getElementById('c-surp');
  var f = frame(box, 280, {t: 26, r: 14, b: 30, l: 46});
  var x = lin(Date.UTC(2011, 0, 1), Date.UTC(2027, 0, 1), f.x0, f.x1), y = lin(-60, 35, f.y0, f.y1);
  var xs = x(Date.UTC(2025, 0, 1));
  el('rect', {x: xs, y: f.y1, width: f.x1 - xs, height: f.y0 - f.y1, 'class': 'shade'}, f.svg);
  yGrid(f, y, {t: [-50, -25, 0, 25], dec: 0}, 'p.b.');
  var stepY = f.W < 560 ? 4 : 2;
  for (var yr = 2012; yr <= 2026; yr += stepY) {
    var xx = x(Date.UTC(yr, 0, 1));
    el('line', {x1: xx, x2: xx, y1: f.y0, y2: f.y0 + 4, 'class': 'axis'}, f.svg);
    el('text', {x: xx, y: f.y0 + 18, 'text-anchor': 'middle'}, f.svg, 'jan/' + yr);
  }
  var px = S.map(function (d) { return x(tsMs(d.d)); });
  var bw = Math.max(3, Math.min(7, (f.x1 - f.x0) / S.length * 0.75));
  S.forEach(function (d, i) {
    if (d.s === 0) { el('circle', {cx: px[i], cy: y(0), r: 2, 'class': 'zdot'}, f.svg); return; }
    var a = y(0), b = y(d.s * 100);
    el('rect', {x: px[i] - bw / 2, y: Math.min(a, b), width: bw, height: Math.abs(a - b), rx: Math.min(2, bw / 2), 'class': d.s > 0 ? 'bpos' : 'bneg'}, f.svg);
  });
  el('line', {x1: f.x0, x2: f.x1, y1: y(0), y2: y(0), 'class': 'zero'}, f.svg);
  legend('lg-surp', [
    {cls: 'box', style: 'background:var(--pos)', label: 'Alta além do esperado (+)'},
    {cls: 'box', style: 'background:var(--neg)', label: 'Corte além do esperado (−)'},
    {cls: 'box', style: 'background:var(--ink-3);opacity:.25', label: 'Após dez/2024 (fora da amostra principal)'}]);
  tooltip(f, box, function (p) {
    var best = -1, bd = 1e9;
    px.forEach(function (v, i) { var dd = Math.abs(v - p); if (dd < bd) { bd = dd; best = i; } });
    if (best < 0 || bd > 30) return null;
    return {x: px[best], d: S[best], marks: [{cx: px[best], cy: y(S[best].s * 100), r: 5, 'class': 'hl'}]};
  }, function (h) {
    var d = h.d;
    return '<b>' + fdate(d.d) + '</b> <span class="muted">· reunião ' + d.r + '</span><br>' +
      'Esperada (Focus): ' + fmt(d.e) + '% · decidida: ' + fmt(d.t) + '%<br>' +
      'Surpresa: <b>' + (d.s === 0 ? 'nenhuma' : fmt(d.s * 100, 0, true) + ' p.b.') + '</b>' +
      (d.main ? '' : '<br><span class="muted">fora da amostra principal</span>');
  });
}

/* ---------- panel 2: impulse responses ---------- */
var st2 = {o: 'rate_total', spec: 'main'};
var SPEC_NAME = {main: 'Especificação base', r9: 'Com controles de pré-tendência'};
var selIrf = document.getElementById('sel-irf');
fillSelect(selIrf, st2.o);
selIrf.addEventListener('change', function () { st2.o = selIrf.value; drawIrf(); });
var seg = document.getElementById('seg-spec');
seg.addEventListener('click', function (ev) {
  var b = ev.target.closest('button'); if (!b) return;
  seg.querySelectorAll('button').forEach(function (x) { x.setAttribute('aria-pressed', x === b ? 'true' : 'false'); });
  st2.spec = b.getAttribute('data-v'); drawIrf();
});
function drawIrf() {
  var box = document.getElementById('c-irf'), o = OUT[st2.o];
  var other = st2.spec === 'main' ? 'r9' : 'main', A = D.irf[st2.spec][st2.o], B = D.irf[other][st2.o];
  var all = A.lo90.concat(A.hi90, [0], B.irf);
  var vmin = Math.min.apply(null, all), vmax = Math.max.apply(null, all), pad = (vmax - vmin) * 0.05;
  var f = frame(box, 320, {t: 26, r: 16, b: 40, l: 46});
  var tk = ticks(vmin - pad, vmax + pad, 5);
  var y = lin(tk.t[0], tk.t[tk.t.length - 1], f.y0, f.y1), x = lin(0, 24, f.x0, f.x1);
  yGrid(f, y, tk, o.unit);
  hAxis(f, x, [0, 3, 6, 9, 12, 15, 18, 21, 24], 3);
  var xs = A.h.map(x);
  el('path', {d: bandPath(xs, A.lo90.map(y), A.hi90.map(y)), 'class': 'band1'}, f.svg);
  el('line', {x1: f.x0, x2: f.x1, y1: y(0), y2: y(0), 'class': 'zero'}, f.svg);
  el('path', {d: linePath(B.h.map(x), B.irf.map(y)), 'class': 'lcmp'}, f.svg);
  el('path', {d: linePath(xs, A.irf.map(y)), 'class': 'l1'}, f.svg);
  legend('lg-irf', [{style: 'background:var(--s1)', label: SPEC_NAME[st2.spec]},
                    {cls: 'box', style: 'background:var(--s1);opacity:.25', label: 'Banda de 90%'},
                    {cls: 'dash', label: SPEC_NAME[other] + ' (comparação)'}]);
  tooltip(f, box, function (p) {
    var h = Math.max(0, Math.min(24, Math.round(x.inv(p))));
    return {x: x(h), h: h, marks: [{cx: x(h), cy: y(A.irf[h]), r: 4.5, 'class': 'mk1'}]};
  }, function (r) {
    var h = r.h;
    return '<b>h = ' + h + (h === 1 ? ' mês' : ' meses') + '</b><br>' + SPEC_NAME[st2.spec] + ': <b>' + fmt(A.irf[h], 2, true) + U(o) + '</b><br>' +
      'IC 90%: ' + fmt(A.lo90[h]) + ' a ' + fmt(A.hi90[h]) + '<br>' +
      '<span class="muted">' + SPEC_NAME[other] + ': ' + fmt(B.irf[h], 2, true) + '<br>p (HAC) ' + fp(A.p[h]) + ' · surpresas ≠ 0: ' + A.nz[h] + '</span>';
  });
  document.getElementById('ro-irf').innerHTML = [12, 24].map(function (h) {
    return 'Em ' + h + ' meses: <b>' + fmt(A.irf[h], 2, true) + U(o) + '</b> (IC 90% ' + fmt(A.lo90[h]) + ' a ' + fmt(A.hi90[h]) + ')';
  }).join(' · ');
}

/* ---------- panel 3: placebo ---------- */
var st3 = {o: 'delinq_total'};
var selPl = document.getElementById('sel-plac');
fillSelect(selPl, st3.o);
selPl.addEventListener('change', function () { st3.o = selPl.value; drawPlac(); });
function drawPlac() {
  var box = document.getElementById('c-plac'), o = OUT[st3.o];
  var P = D.irf.placebo[st3.o], M = D.irf.main[st3.o], n = P.h.length;
  var mlo = M.lo90.slice(0, n), mhi = M.hi90.slice(0, n), mirf = M.irf.slice(0, n);
  var all = P.lo90.concat(P.hi90, mlo, mhi, [0]);
  var vmin = Math.min.apply(null, all), vmax = Math.max.apply(null, all), pad = (vmax - vmin) * 0.05;
  var f = frame(box, 300, {t: 26, r: 16, b: 40, l: 46});
  var tk = ticks(vmin - pad, vmax + pad, 5);
  var y = lin(tk.t[0], tk.t[tk.t.length - 1], f.y0, f.y1), x = lin(0, n - 1, f.x0, f.x1);
  yGrid(f, y, tk, o.unit);
  hAxis(f, x, P.h, f.W >= 480 ? 1 : 2);
  var xs = P.h.map(x);
  el('path', {d: bandPath(xs, mlo.map(y), mhi.map(y)), 'class': 'band1'}, f.svg);
  el('path', {d: bandPath(xs, P.lo90.map(y), P.hi90.map(y)), 'class': 'band2'}, f.svg);
  el('line', {x1: f.x0, x2: f.x1, y1: y(0), y2: y(0), 'class': 'zero'}, f.svg);
  el('path', {d: linePath(xs, mirf.map(y)), 'class': 'l1'}, f.svg);
  el('path', {d: linePath(xs, P.irf.map(y)), 'class': 'l2'}, f.svg);
  legend('lg-plac', [{style: 'background:var(--s1)', label: 'Efeito estimado (surpresa em t)'},
                     {style: 'background:var(--s2)', label: 'Placebo (surpresa em t + 12)'},
                     {cls: 'box', style: 'background:var(--ink-3);opacity:.25', label: 'Bandas de 90%'}]);
  tooltip(f, box, function (p) {
    var h = Math.max(0, Math.min(n - 1, Math.round(x.inv(p))));
    return {x: x(h), h: h, marks: [{cx: x(h), cy: y(mirf[h]), r: 4.5, 'class': 'mk1'}, {cx: x(h), cy: y(P.irf[h]), r: 4.5, 'class': 'mk2'}]};
  }, function (r) {
    var h = r.h;
    return '<b>h = ' + h + (h === 1 ? ' mês' : ' meses') + '</b><br>Efeito (t): ' + fmt(mirf[h], 2, true) + U(o) +
      '<br>Placebo (t + 12): <b>' + fmt(P.irf[h], 2, true) + U(o) + '</b> <span class="muted">[' + fmt(P.lo90[h]) + '; ' + fmt(P.hi90[h]) + ']</span>';
  });
  var rows = D.placebo[st3.o], bad = rows.filter(function (r) { return r.excl; }).map(function (r) { return r.h; });
  document.getElementById('st-plac').innerHTML = (bad.length ? '<span class="badge warn">Placebo falha</span>' : '<span class="badge">Placebo passa</span>') +
    '<span>A banda de 90% do placebo ' + (bad.length ? 'exclui zero em h = ' + bad.join(', ') :
    'inclui zero em h = ' + rows.map(function (r) { return r.h; }).join(', ')) + '.</span>';
}

drawSurp(); drawIrf(); drawPlac();
onResize(document.getElementById('c-surp'), drawSurp);
onResize(document.getElementById('c-irf'), drawIrf);
onResize(document.getElementById('c-plac'), drawPlac);
})();
</script>
</body>
</html>
"""


if __name__ == "__main__":
    main()
