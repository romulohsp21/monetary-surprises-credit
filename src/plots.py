"""Figures. Plain matplotlib, one consistent style."""
from __future__ import annotations

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from .config import MAIN_OUTCOMES, OUTCOME_LABELS  # noqa: E402

BLUE, ORANGE, GREY, RED, GREEN = "#1f4e79", "#d9822b", "#7f7f7f", "#b22222", "#2e7d32"
plt.rcParams.update({"font.size": 9, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.grid": True, "grid.alpha": 0.25, "figure.dpi": 130})
COLS = ["total", "pf", "pj"]
COL_TITLES = {"total": "Total", "pf": "Households (PF)", "pj": "Firms (PJ)"}
ROW_TITLES = {"rates": "Lending rate (p.p.)", "concessions": "Real new loans (%)",
              "delinquency": "Delinquency 90+ (p.p.)"}


def _band(ax, d, color=BLUE, label=None):
    ax.fill_between(d["h"], d["lo90"], d["hi90"], color=color, alpha=0.15, lw=0)
    ax.fill_between(d["h"], d["lo68"], d["hi68"], color=color, alpha=0.30, lw=0)
    ax.plot(d["h"], d["irf"], color=color, lw=1.8, label=label)
    ax.axhline(0, color="black", lw=0.7)


def fig_irf_grid(df, path, title=""):
    fig, axes = plt.subplots(3, 3, figsize=(10, 8), sharex=True)
    for i, (block, ys) in enumerate(MAIN_OUTCOMES.items()):
        for j, y in enumerate(ys):
            ax = axes[i, j]
            d = df[df.outcome == y].sort_values("h")
            _band(ax, d)
            if i == 0:
                ax.set_title(COL_TITLES[COLS[j]], fontweight="bold")
            if j == 0:
                ax.set_ylabel(ROW_TITLES[block])
            if i == 2:
                ax.set_xlabel("months after the surprise (h)")
            n = d["n_nonzero"].iloc[-1] if len(d) else 0
            ax.text(0.02, 0.95, f"non-zero surprises at max h: {n}", transform=ax.transAxes,
                    fontsize=7, va="top", color=GREY)
    fig.suptitle(title + "\nline: estimate; dark band 68%, light band 90% (Newey-West HAC, lag h+1)",
                 fontsize=10)
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)


def fig_pf_vs_pj(df, path):
    fig, axes = plt.subplots(1, 3, figsize=(11, 3.4))
    for ax, (block, ys) in zip(axes, MAIN_OUTCOMES.items()):
        for y, c, lab in [(ys[1], ORANGE, "Households (PF)"), (ys[2], BLUE, "Firms (PJ)")]:
            d = df[df.outcome == y].sort_values("h")
            ax.fill_between(d["h"], d["lo90"], d["hi90"], color=c, alpha=0.13, lw=0)
            ax.plot(d["h"], d["irf"], color=c, lw=1.8, label=lab)
        ax.axhline(0, color="black", lw=0.7)
        ax.set_title(ROW_TITLES[block])
        ax.set_xlabel("months (h)")
    axes[0].legend(frameon=False)
    fig.suptitle("Households vs firms: response to a +25 bp surprise (90% bands)", fontsize=10)
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)


def fig_robustness(main, others, path, title="Robustness: point estimates vs main 90% band"):
    colors = [ORANGE, RED, GREEN, GREY]
    fig, axes = plt.subplots(3, 3, figsize=(10, 8), sharex=True)
    for i, (block, ys) in enumerate(MAIN_OUTCOMES.items()):
        for j, y in enumerate(ys):
            ax = axes[i, j]
            d = main[main.outcome == y].sort_values("h")
            ax.fill_between(d["h"], d["lo90"], d["hi90"], color=BLUE, alpha=0.15, lw=0)
            ax.plot(d["h"], d["irf"], color=BLUE, lw=1.8, label="main")
            for o, c in zip(others, colors):
                e = o[o.outcome == y].sort_values("h")
                ax.plot(e["h"], e["irf"], color=c, lw=1.2, ls="--", label=e["spec"].iloc[0])
            ax.axhline(0, color="black", lw=0.7)
            if i == 0:
                ax.set_title(COL_TITLES[COLS[j]], fontweight="bold")
            if j == 0:
                ax.set_ylabel(ROW_TITLES[block])
    axes[0, 0].legend(frameon=False, fontsize=7)
    fig.suptitle(title, fontsize=10)
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)


def fig_selic(df, path):
    fig, ax = plt.subplots(figsize=(5.5, 3.4))
    _band(ax, df.sort_values("h"))
    ax.set_xlabel("months after the surprise (h)")
    ax.set_ylabel("Selic target, monthly avg (p.p.)")
    ax.set_title("Auxiliary: the Selic path after a +25 bp surprise\n(main specification, 68%/90% bands)",
                 fontsize=9)
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)


def fig_surprises(p, table, path):
    fig, (a1, a2) = plt.subplots(2, 1, figsize=(10, 5.5), sharex=True,
                                 gridspec_kw={"height_ratios": [2, 1.3]})
    t = table.copy()
    a1.step(t["decision_date"], t["target"], where="post", color=BLUE, lw=1.5,
            label="Selic target decided")
    a1.scatter(t["decision_date"], t["expected"], s=8, color=ORANGE, zorder=3,
               label="Focus median for that meeting (last survey before the meeting)")
    a1.set_ylabel("% p.a.")
    a1.legend(frameon=False, fontsize=8)
    nz = t[t["surprise"].abs() > 1e-9]
    z = t[t["surprise"].abs() <= 1e-9]
    a2.vlines(nz["decision_date"], 0, nz["surprise"], color=RED, lw=1.5)
    a2.scatter(nz["decision_date"], nz["surprise"], color=RED, s=14, zorder=3,
               label=f"non-zero surprise ({len(nz)})")
    a2.scatter(z["decision_date"], z["surprise"], color=GREY, s=5,
               label=f"decision = consensus ({len(z)})")
    a2.axhline(0, color="black", lw=0.7)
    a2.axvspan(pd.Timestamp("2025-01-01"), t["decision_date"].max() + pd.Timedelta(days=20),
               color=GREY, alpha=0.12)
    a2.text(pd.Timestamp("2025-02-01"), -0.45, "outside main\nsample", fontsize=7, color=GREY)
    a2.set_ylabel("surprise (p.p.)")
    a2.legend(frameon=False, fontsize=8, loc="lower left")
    fig.suptitle("Copom decisions vs Focus expectations, Mar/2011-Dec/2026", fontsize=10)
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)


def fig_permutation(draws, obs, path, h=12):
    from .config import MAIN_OUTCOMES as MO
    fig, axes = plt.subplots(3, 3, figsize=(10, 7))
    for i, (block, ys) in enumerate(MO.items()):
        for j, y in enumerate(ys):
            ax = axes[i, j]
            d = draws[(y, h)]
            ax.hist(d, bins=40, color=GREY, alpha=0.7)
            ax.axvline(obs[(y, h)], color=RED, lw=1.8)
            pv = np.mean(np.abs(d) >= abs(obs[(y, h)]))
            ax.set_title(f"{OUTCOME_LABELS[y].split('(')[0].strip()}\nperm. p = {pv:.2f}", fontsize=8)
    fig.suptitle(f"Randomisation inference at h = {h}: estimate (red) vs 1,000 permutations "
                 "of surprises across meeting months", fontsize=10)
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)


def fig_delinquency(p, path):
    fig, ax = plt.subplots(figsize=(9, 3.6))
    idx = p.index.to_timestamp()
    for y, c, lab in [("delinq_total", "black", "Total"), ("delinq_pf", ORANGE, "Households (PF)"),
                      ("delinq_pj", BLUE, "Firms (PJ)")]:
        ax.plot(idx, p[y], color=c, lw=1.5, label=lab)
    ax.axvspan(pd.Timestamp("2025-01-01"), idx.max(), color=GREY, alpha=0.15)
    ax.text(pd.Timestamp("2025-02-01"), ax.get_ylim()[1] * 0.97,
            "CMN Res. 4,966 in force\n(excluded from main sample)", fontsize=7, va="top")
    ax.set_ylabel("% of loan book 90+ days overdue")
    ax.legend(frameon=False, fontsize=8, loc="upper left")
    ax.set_title("Delinquency and the January 2025 accounting change", fontsize=10)
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)


def fig_replication(rep, path):
    labels = {"lconc_pf_long": "PF long-term", "lconc_pj_long": "PJ long-term",
              "lconc_free_pf": "PF free total*", "lconc_free_pj": "PJ free total"}
    fig, axes = plt.subplots(1, 4, figsize=(12, 3.3), sharey=True)
    for ax, (y, lab) in zip(axes, labels.items()):
        d = rep[rep.outcome == y].sort_values("h")
        x = np.arange(len(d))
        ax.errorbar(x - 0.12, d["m_hc1"], yerr=1.645 * d["se_hc1"], fmt="o", color=BLUE,
                    label="this replication (90%, HC1)")
        ax.errorbar(x + 0.12, d["bcb_m"], yerr=1.645 * d["bcb_se"], fmt="s", color=ORANGE,
                    label="BCB (2026) Table 1")
        ax.axhline(0, color="black", lw=0.7)
        ax.set_xticks(x, [f"h={h}" for h in d["h"]])
        ax.set_title(lab)
    axes[0].set_ylabel("% change in new loans per 1 p.p. Selic")
    axes[0].legend(frameon=False, fontsize=7)
    fig.suptitle("Approximate replication of the BCB (2026) LP-IV cumulative multipliers, "
                 "Mar/2011-Dec/2025 (*BCB: PF free ex cash card)", fontsize=10)
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)
