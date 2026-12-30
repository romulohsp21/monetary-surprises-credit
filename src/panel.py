"""Assemble the monthly dataset used by the local projections."""
from __future__ import annotations

import numpy as np
import pandas as pd

from . import data
from .surprises import build_meeting_surprises, monthly_shocks

PF_LONG = ["conc_pf_naoconsig", "conc_pf_consig", "conc_pf_bens", "conc_pf_arrend"]
PJ_LONG = ["conc_pj_giro", "conc_pj_bens", "conc_pj_arrend"]
CONC = ["conc_total", "conc_pf", "conc_pj", "conc_free_pf", "conc_free_pj"]


def _monthly(df: pd.DataFrame) -> pd.Series:
    s = df.set_index("date")["value"]
    s.index = s.index.to_period("M")
    return s


def build_panel(refresh: bool = False):
    sgs = data.fetch_all_sgs(refresh)
    meetings = data.fetch_copom_meetings(refresh)
    focus = data.fetch_focus_selic(refresh=refresh)

    # Selic target: daily -> monthly average and end-of-month level
    d = sgs["selic_target"].set_index("date")["value"]
    d = d[d.index <= pd.Timestamp("2026-12-31")]
    selic_avg = d.groupby(d.index.to_period("M")).mean()
    selic_eom = d.groupby(d.index.to_period("M")).last()

    p = pd.DataFrame(index=pd.period_range("2009-01", "2026-12", freq="M"))
    p.index.name = "month"
    p["selic_avg"] = selic_avg
    p["selic_eom"] = selic_eom
    p["d_selic"] = p["selic_eom"].diff()
    p["ipca"] = _monthly(sgs["ipca_mom"])
    p["ipca_index"] = (1 + p["ipca"] / 100).cumprod()
    # rebase: Dec 2024 = 1 (affects only the level of log concessions, not changes)
    p["ipca_index"] = p["ipca_index"] / p.loc[pd.Period("2024-12", "M"), "ipca_index"]
    p["dl_ibc"] = 100 * np.log(_monthly(sgs["ibcbr_sa"])).diff()
    # 12-month pre-shock changes (post-hoc robustness R9, see docs/design.md addendum)
    p["selic_pre12"] = p["selic_eom"].shift(1) - p["selic_eom"].shift(13)

    for name in ["rate_total", "rate_pf", "rate_pj", "rate_free_pf", "rate_free_pj",
                 "delinq_total", "delinq_pf", "delinq_pj"] + CONC + PF_LONG + PJ_LONG:
        p[name] = _monthly(sgs[name])

    p["conc_pf_long"] = p[PF_LONG].sum(axis=1, min_count=len(PF_LONG))
    p["conc_pj_long"] = p[PJ_LONG].sum(axis=1, min_count=len(PJ_LONG))
    # post-hoc replication sensitivity: PJ long-term without revolving working capital
    p["conc_pj_giro_rot"] = _monthly(sgs["conc_pj_giro_rot"])
    p["conc_pj_long_exrot"] = p["conc_pj_long"] - p["conc_pj_giro_rot"]
    for name in CONC + ["conc_pf_long", "conc_pj_long", "conc_pj_long_exrot"]:
        p["l" + name] = 100 * np.log(p[name] / p["ipca_index"])
    p["l_ibc"] = 100 * np.log(_monthly(sgs["ibcbr_sa"]))
    # household-minus-firm gaps: a direct test of PF vs PJ differences (post hoc)
    p["rate_gap"] = p["rate_pf"] - p["rate_pj"]
    p["lconc_gap"] = p["lconc_pf"] - p["lconc_pj"]
    p["delinq_gap"] = p["delinq_pf"] - p["delinq_pj"]

    table = build_meeting_surprises(meetings, focus)
    shocks = monthly_shocks(table, "2009-01", "2026-12")
    # before March 2011 the surprise series is not built: leave as missing
    shocks.loc[shocks.index < pd.Period("2011-03", "M"),
               ["surprise", "decision_change", "path_surprise"]] = np.nan
    p = p.join(shocks)
    p["s_pos"] = p["surprise"].clip(lower=0)
    p["s_neg"] = p["surprise"].clip(upper=0)
    return p, table
