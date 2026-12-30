"""Build Copom monetary-policy surprises from the Focus survey.

surprise_m = target decided at meeting m
             - median Focus expectation for meeting m taken from the LAST survey
               dated strictly before the first day of the (two-day) meeting.

Nothing dated on or after the first meeting day is used, so the expectation is
free of look-ahead by construction (tested in tests/test_surprises.py).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

MEETINGS_PER_YEAR = 8
PATH_AHEAD = 4          # path surprise: meeting four meetings ahead (~6 months)
PATH_POST_DAYS = 7      # post-meeting survey: last one dated <= decision + 7 days


def label_meetings(meetings: pd.DataFrame) -> pd.DataFrame:
    """Attach the Focus key 'Rk/YYYY' (k = order of the ordinary meeting in its year)."""
    m = meetings[~meetings["extraordinary"].astype(bool)].copy()
    m = m.sort_values("decision_date").reset_index(drop=True)
    m["year"] = m["decision_date"].dt.year
    m["k"] = m.groupby("year").cumcount() + 1
    m["reuniao"] = "R" + m["k"].astype(str) + "/" + m["year"].astype(str)
    m["prev_target"] = m["target"].shift(1)
    m["decision_change"] = m["target"] - m["prev_target"]
    # The meeting starts the day before the decision is announced.
    m["first_day"] = m["decision_date"] - pd.Timedelta(days=1)
    return m


def _key_ahead(year: int, k: int, ahead: int) -> str:
    idx = year * MEETINGS_PER_YEAR + (k - 1) + ahead
    return f"R{idx % MEETINGS_PER_YEAR + 1}/{idx // MEETINGS_PER_YEAR}"


def last_survey_before(focus: pd.DataFrame, reuniao: str, cutoff: pd.Timestamp,
                       inclusive: bool = False):
    """Median from the last survey for `reuniao` dated < cutoff (or <= if inclusive)."""
    g = focus[focus["Reuniao"] == reuniao]
    g = g[g["Data"] <= cutoff] if inclusive else g[g["Data"] < cutoff]
    if g.empty:
        return pd.NaT, np.nan
    row = g.loc[g["Data"].idxmax()]
    return row["Data"], float(row["Mediana"])


def build_meeting_surprises(meetings: pd.DataFrame, focus: pd.DataFrame,
                            start: str = "2011-03-01", base: int = 0) -> pd.DataFrame:
    f = focus[focus["baseCalculo"] == base]
    m = label_meetings(meetings)
    m = m[m["decision_date"] >= start].copy()
    recs = []
    for r in m.itertuples(index=False):
        sdate, med = last_survey_before(f, r.reuniao, r.first_day)
        ahead = _key_ahead(r.year, r.k, PATH_AHEAD)
        pre_d, pre = last_survey_before(f, ahead, r.first_day)
        post_d, post = last_survey_before(
            f, ahead, r.decision_date + pd.Timedelta(days=PATH_POST_DAYS), inclusive=True)
        if pd.isna(post_d) or post_d <= r.decision_date:
            post = np.nan           # no survey after the decision yet
        recs.append(dict(meeting=r.meeting, reuniao=r.reuniao, decision_date=r.decision_date,
                         first_day=r.first_day, survey_date=sdate, expected=med,
                         target=r.target, prev_target=r.prev_target,
                         decision_change=r.decision_change,
                         path_meeting=ahead, path_pre_date=pre_d, path_post_date=post_d,
                         path_surprise=post - pre))
    out = pd.DataFrame(recs)
    out["surprise"] = (out["target"] - out["expected"]).round(4)
    return out


def monthly_shocks(table: pd.DataFrame, start: str, end: str) -> pd.DataFrame:
    """Sum meeting-level variables within calendar months; zero in months without meetings."""
    idx = pd.period_range(start, end, freq="M")
    t = table.copy()
    t["month"] = t["decision_date"].dt.to_period("M")
    agg = t.groupby("month").agg(surprise=("surprise", "sum"),
                                 decision_change=("decision_change", "sum"),
                                 path_surprise=("path_surprise", lambda x: x.sum(min_count=1)),
                                 n_meetings=("meeting", "count"))
    out = agg.reindex(idx)
    out["n_meetings"] = out["n_meetings"].fillna(0).astype(int)
    out[["surprise", "decision_change"]] = out[["surprise", "decision_change"]].fillna(0.0)
    # months without a meeting have no path revision: zero
    out.loc[out["n_meetings"] == 0, "path_surprise"] = 0.0
    out["meeting_month"] = out["n_meetings"] > 0
    out.index.name = "month"
    return out
