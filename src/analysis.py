"""Run the pre-registered analysis (docs/design.md) and write results/."""
from __future__ import annotations

import numpy as np
import pandas as pd

from . import lp as L
from . import plots
from .config import (BCB_REPLICATION_END, EXTENDED_END, FIGURES, HORIZONS, MAIN_END,
                     MAIN_OUTCOMES, OUTCOME_LABELS, PROCESSED, SHOCK_SCALE, TABLES)

MAIN9 = [y for block in MAIN_OUTCOMES.values() for y in block]
HEADLINE_H = [3, 6, 12, 24]
N_PERM = 1000
SEED = 20261229

# Point estimates published in BCB (2026), Relatorio de Politica Monetaria, March 2026,
# Box "Politica Monetaria e o canal de credito", Table 1 (m(h), % per 1 p.p. Selic;
# standard errors in parentheses in the original). Transcribed by hand.
BCB_TABLE1 = {
    ("lconc_pf_long", 3): (-2.7, 3.0), ("lconc_pf_long", 6): (-3.7, 2.1),
    ("lconc_pf_long", 9): (-3.9, 1.5), ("lconc_pf_long", 12): (-3.7, 1.7),
    ("lconc_pj_long", 3): (-6.9, 4.6), ("lconc_pj_long", 6): (-5.5, 2.9),
    ("lconc_pj_long", 9): (-6.2, 2.1), ("lconc_pj_long", 12): (-6.2, 1.9),
    ("lconc_free_pj", 3): (-0.7, 1.8), ("lconc_free_pj", 6): (-0.5, 1.7),
    ("lconc_free_pj", 9): (-0.8, 1.6), ("lconc_free_pj", 12): (-0.7, 1.6),
}
BCB_NOTE = ("BCB 'PF livre ex cartao a vista' (-0.6, -1.2, -1.3, -1.4 at h=3,6,9,12) is "
            "compared with PF free total here, which includes cash credit-card purchases.")


def md_table(df: pd.DataFrame, floatfmt: str = "{:.2f}") -> str:
    cols = list(df.columns)
    lines = ["| " + " | ".join(map(str, cols)) + " |", "|" + "---|" * len(cols)]
    for i in range(len(df)):
        cells = []
        for c in cols:
            v = df[c].iloc[i]
            if pd.api.types.is_integer_dtype(df[c]) or c in ("h", "n", "obs"):
                cells.append(str(int(v)) if pd.notna(v) else "")
            elif isinstance(v, (float, np.floating)):
                cells.append("" if np.isnan(v) else floatfmt.format(v))
            else:
                cells.append(str(v))
        lines.append("| " + " | ".join(cells) + " |")
    return "\n".join(lines) + "\n"


def write(df: pd.DataFrame, name: str, md: bool = True, note: str = "") -> None:
    TABLES.mkdir(parents=True, exist_ok=True)
    df.to_csv(TABLES / f"{name}.csv", index=False)
    if md:
        text = md_table(df)
        if note:
            text += "\n" + note + "\n"
        (TABLES / f"{name}.md").write_text(text, encoding="utf-8")


def run_spec(p, outcomes, shock, end, horizons=HORIZONS, label="main", scale=SHOCK_SCALE, **kw):
    frames = []
    for y in outcomes:
        r = L.lp(p, y, shock, horizons, end, **kw)
        frames.append(r)
    out = L.add_bands(pd.concat(frames, ignore_index=True), scale)
    out["spec"] = label
    return out


def permutation_placebo(p, outcomes, horizons, end, n_perm=N_PERM, seed=SEED):
    """Randomisation inference: permute monthly surprise values across months that
    had a Copom meeting; re-estimate beta_h with the main design."""
    rng = np.random.default_rng(seed)
    months = p.index[(p["meeting_month"] == True) & p["surprise"].notna()]  # noqa: E712
    vals = p.loc[months, "surprise"].to_numpy()
    designs = {}
    for y in outcomes:
        for h in horizons:
            Y, X = L.design(p, y, ["surprise"], h, end)
            designs[(y, h)] = (Y.to_numpy(), X.to_numpy(), X.index, list(X.columns).index("surprise"))
    obs = {k: L.ols_beta(Yv, Xv, c) for k, (Yv, Xv, _, c) in designs.items()}
    draws = {k: np.empty(n_perm) for k in designs}
    base = p["surprise"].copy()
    for b in range(n_perm):
        s = base.copy()
        s.loc[months] = rng.permutation(vals)
        for k, (Yv, Xv, idx, c) in designs.items():
            Xp = Xv.copy()
            Xp[:, c] = s.loc[idx].to_numpy()
            draws[k][b] = L.ols_beta(Yv, Xp, c)
    rows = []
    for k in designs:
        d = draws[k]
        rows.append(dict(outcome=k[0], h=k[1], irf=obs[k] * SHOCK_SCALE,
                         perm_p=float(np.mean(np.abs(d) >= abs(obs[k]))),
                         perm_sd=float(np.std(d) * SHOCK_SCALE)))
    return pd.DataFrame(rows), {k: v * SHOCK_SCALE for k, v in draws.items()}, \
        {k: v * SHOCK_SCALE for k, v in obs.items()}


def headline(df, horizons=HEADLINE_H):
    d = df[df["h"].isin(horizons)].copy()
    d["label"] = d["outcome"].map(OUTCOME_LABELS)
    d["ci90"] = d.apply(lambda r: f"[{r.lo90:.2f}, {r.hi90:.2f}]", axis=1)
    return d[["label", "h", "irf", "se_s", "ci90", "pval", "mde80_5pct", "n", "n_nonzero"]] \
        .rename(columns={"irf": "response_per_25bp", "se_s": "se", "pval": "p_value",
                         "mde80_5pct": "MDE_80pct_power", "n": "obs",
                         "n_nonzero": "nonzero_surprises"})


def run(p: pd.DataFrame, table: pd.DataFrame) -> dict:
    FIGURES.mkdir(parents=True, exist_ok=True)
    PROCESSED.mkdir(parents=True, exist_ok=True)
    p.reset_index().assign(month=lambda d: d["month"].astype(str)) \
        .to_csv(PROCESSED / "monthly_panel.csv", index=False)

    # ---------------------------------------------------------------- surprises
    st = table.copy()
    for c in ["decision_date", "first_day", "survey_date", "path_pre_date", "path_post_date"]:
        st[c] = pd.to_datetime(st[c]).dt.date
    write(st, "copom_surprises", md=False)
    nz = st[st["surprise"].abs() > 1e-9]
    counts = pd.DataFrame([
        dict(window="Mar/2011-Dec/2024", meetings=int((pd.to_datetime(st.decision_date) <= "2024-12-31").sum()),
             nonzero=int((pd.to_datetime(nz.decision_date) <= "2024-12-31").sum())),
        dict(window="Mar/2011-Dec/2025", meetings=int((pd.to_datetime(st.decision_date) <= "2025-12-31").sum()),
             nonzero=int((pd.to_datetime(nz.decision_date) <= "2025-12-31").sum())),
        dict(window="Mar/2011-Dec/2026", meetings=len(st), nonzero=len(nz)),
    ])
    sizes = nz["surprise"].value_counts().sort_index()
    counts_note = "Non-zero surprise sizes (full window): " + ", ".join(
        f"{k:+.2f} p.p. x{v}" for k, v in sizes.items())
    write(counts, "surprise_counts", note=counts_note)
    write(nz[["meeting", "reuniao", "decision_date", "survey_date", "expected", "prev_target",
              "target", "surprise"]], "nonzero_surprises")

    # ---------------------------------------------------------------- main
    main = run_spec(p, MAIN9, "surprise", MAIN_END)
    hl = headline(main)
    write(hl, "headline_main")

    # ---------------------------------------------------------------- robustness
    covid = pd.Series((p.index >= pd.Period("2020-01", "M")) & (p.index <= pd.Period("2021-12", "M")),
                      index=p.index)
    r1 = run_spec(p, MAIN9, "surprise", MAIN_END, label="R1 excl. 2020-21", exclude=covid)
    r2 = run_spec(p, MAIN9, "surprise", EXTENDED_END, label="R2 extended to 2026-11",
                  regime_dummies=True)
    r3 = run_spec(p, MAIN9, "decision_change", MAIN_END, label="R3 full decision (not a shock)")
    r4 = run_spec(p, MAIN9, "path_surprise", MAIN_END, label="R4 path surprise (exploratory)")
    r5a = run_spec(p.assign(surprise_lead12=p["surprise"].shift(-12)), MAIN9, "surprise_lead12",
                   MAIN_END, horizons=range(0, 12), label="R5a placebo: surprise 12m ahead")
    r6 = run_spec(p, MAIN9, ["s_pos", "s_neg"], MAIN_END, label="R6 sign split")
    r7 = run_spec(p, MAIN9, "surprise", MAIN_END, label="R7 lag-augmented, HC1", hac=False,
                  shock_lags=3)
    extra = ["rate_free_pf", "rate_free_pj", "lconc_free_pf", "lconc_free_pj",
             "lconc_pf_long", "lconc_pj_long"]
    r8 = run_spec(p, extra, "surprise", MAIN_END, label="R8 free-credit sub-aggregates")
    # post-hoc (added after the lead placebo R5a failed; see design.md addendum)
    r9 = run_spec(p, MAIN9, "surprise", MAIN_END, label="R9 post hoc: + 12m pre-trend controls",
                  pretrend=True)
    # post hoc: direct test of household-minus-firm differences
    gap = run_spec(p, ["rate_gap", "lconc_gap", "delinq_gap"], "surprise", MAIN_END,
                   label="post hoc: PF minus PJ")
    g = gap[gap.h.isin(HEADLINE_H)].copy()
    g["label"] = g["outcome"].map({"rate_gap": "Lending rate PF - PJ (p.p.)",
                                   "lconc_gap": "Real new loans PF - PJ (%)",
                                   "delinq_gap": "Delinquency PF - PJ (p.p.)"})
    write(g[["label", "h", "irf", "se_s", "lo90", "hi90", "pval"]], "posthoc_pf_minus_pj",
          note="Post hoc. Same main specification with the household-minus-firm gap as outcome.")
    # auxiliary, descriptive: how the Selic path itself moves after a surprise
    aux = run_spec(p, ["selic_avg"], "surprise", MAIN_END, label="aux: Selic path")
    write(aux[aux.h.isin([0, 3, 6, 12, 24])][["h", "irf", "se_s", "lo90", "hi90", "n"]],
          "aux_selic_response",
          note="Monthly average Selic target (p.p.) after a +25 bp surprise; main specification.")

    perm_tab, perm_draws, perm_obs = permutation_placebo(p, MAIN9, HEADLINE_H, MAIN_END)
    perm_tab["label"] = perm_tab["outcome"].map(OUTCOME_LABELS)
    write(perm_tab[["label", "h", "irf", "perm_sd", "perm_p"]], "placebo_permutation")

    allirf = pd.concat([main, r1, r2, r3, r4, r5a, r6, r7, r8, r9, gap, aux], ignore_index=True)
    write(allirf, "irf_all_specs", md=False)

    # robustness summary at h = 6, 12, 24
    rows = []
    for spec_df in [main, r1, r2, r7, r9]:
        for y in MAIN9:
            for h in [6, 12, 24]:
                r = spec_df[(spec_df.outcome == y) & (spec_df.h == h)].iloc[0]
                rows.append(dict(outcome=OUTCOME_LABELS[y], h=h, spec=r["spec"],
                                 irf=r["irf"], lo90=r["lo90"], hi90=r["hi90"], n=r["n"]))
    rob = pd.DataFrame(rows).pivot_table(index=["outcome", "h"], columns="spec",
                                         values="irf", sort=False).reset_index()
    write(rob, "robustness_summary")
    sign = r6[r6.h.isin([6, 12, 24])].copy()
    sign["label"] = sign["outcome"].map(OUTCOME_LABELS)
    write(sign[["label", "shock", "h", "irf", "se_s", "lo90", "hi90", "n_nonzero"]],
          "robustness_sign_split",
          note="Both coefficients are scaled per +25 bp of the regressor (s_pos = max(s,0), "
               "s_neg = min(s,0)); under symmetry they are equal. The response to a 25 bp "
               "DOVISH surprise is minus the s_neg row. About 8-9 events per sign: indicative only.")
    alt = pd.concat([r3, r4])
    alt = alt[alt.h.isin([6, 12, 24])].copy()
    alt["label"] = alt["outcome"].map(OUTCOME_LABELS)
    write(alt[["spec", "label", "h", "irf", "se_s", "lo90", "hi90"]], "robustness_alt_regressors")
    lead = r5a[r5a.h.isin([3, 6, 11])].copy()
    lead["label"] = lead["outcome"].map(OUTCOME_LABELS)
    write(lead[["label", "h", "irf", "se_s", "lo90", "hi90", "pval"]], "placebo_lead12")
    r8h = headline(r8, [3, 6, 12, 24])
    write(r8h, "robustness_free_credit")

    # ---------------------------------------------------------------- replication
    rep = []
    for y in ["lconc_pf_long", "lconc_pj_long", "lconc_free_pf", "lconc_free_pj"]:
        for h in [3, 6, 9, 12]:
            r = L.lp_iv_multiplier(p, y, h, BCB_REPLICATION_END)
            bcb = BCB_TABLE1.get((y, h), (np.nan, np.nan))
            if y == "lconc_free_pf":
                bcb = {3: (-0.6, 2.6), 6: (-1.2, 1.9), 9: (-1.3, 1.4), 12: (-1.4, 1.5)}[h]
            r["bcb_m"], r["bcb_se"] = bcb
            rep.append(r)
    rep = pd.DataFrame(rep)
    rep["label"] = rep["outcome"].map(OUTCOME_LABELS)
    rep_out = rep[["label", "h", "m_hc1", "se_hc1", "se_hac", "first_stage_F_robust", "n",
                   "bcb_m", "bcb_se"]]
    write(rep_out, "replication_bcb2026", note=BCB_NOTE)

    # post-hoc replication sensitivity (labeled; not part of the frozen design)
    sens = []
    variants = [("pre-registered", "dummies", "diff"), ("STL SA", "stl", "diff"),
                ("STL SA + level controls", "stl", "levels")]
    for y in ["lconc_pf_long", "lconc_pj_long", "lconc_pj_long_exrot"]:
        for name, sa, ctl in variants:
            for h in [6, 12]:
                r = L.lp_iv_multiplier(p, y, h, BCB_REPLICATION_END, sa=sa, controls=ctl)
                r["variant"] = name
                sens.append(r)
    sens = pd.DataFrame(sens)
    sens["label"] = sens["outcome"].map({**OUTCOME_LABELS, "lconc_pj_long_exrot":
                                         "New loans, long-term free credit, firms, excl. revolving working capital"})
    write(sens[["label", "variant", "h", "m_hc1", "se_hc1", "first_stage_F_robust", "n"]],
          "replication_sensitivity_posthoc",
          note="Post hoc, added after the pre-registered replication. BCB (2026): PF long-term "
               "-3.7 (h=6), -3.7 (h=12); PJ long-term -5.5 (h=6), -6.2 (h=12).")

    # ---------------------------------------------------------------- figures
    plots.fig_surprises(p, table, FIGURES / "fig1_surprises.png")
    plots.fig_irf_grid(main, FIGURES / "fig2_irf_main.png",
                       title="Response to a +25 bp Copom surprise (main sample, outcomes to Dec/2024)")
    plots.fig_pf_vs_pj(main, FIGURES / "fig3_pf_vs_pj.png")
    plots.fig_robustness(main, [r1, r2, r7, r9], FIGURES / "fig4_robustness.png")
    plots.fig_selic(aux, FIGURES / "fig10_selic_path.png")
    plots.fig_robustness(main, [r3, r4], FIGURES / "fig5_alt_regressors.png",
                         title="Alternative regressors (labeled robustness; per +25 bp)")
    plots.fig_irf_grid(r5a, FIGURES / "fig6_placebo_lead.png",
                       title="Placebo: surprise dated 12 months AFTER the outcome window")
    plots.fig_permutation(perm_draws, perm_obs, FIGURES / "fig7_permutation.png", h=12)
    plots.fig_delinquency(p, FIGURES / "fig8_delinquency_break.png")
    plots.fig_replication(rep, FIGURES / "fig9_replication_bcb.png")
    return dict(main=main, headline=hl, rep=rep_out, perm=perm_tab, counts=counts)
