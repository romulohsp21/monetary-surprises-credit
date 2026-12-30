"""The surprise must be built only from expectations dated before each meeting."""
import numpy as np
import pandas as pd

from src.surprises import build_meeting_surprises, label_meetings, monthly_shocks


def test_survey_strictly_before_first_meeting_day(panel_and_table):
    _, t = panel_and_table
    assert t["survey_date"].notna().all()
    assert (t["survey_date"] < t["first_day"]).all()
    assert (t["first_day"] == t["decision_date"] - pd.Timedelta(days=1)).all()
    # and it is never stale by more than one business week
    assert ((t["decision_date"] - t["survey_date"]).dt.days <= 7).all()


def test_uses_the_last_eligible_survey(panel_and_table, focus):
    _, t = panel_and_table
    f = focus[focus["baseCalculo"] == 0]
    for r in t.itertuples():
        g = f[(f["Reuniao"] == r.reuniao) & (f["Data"] < r.first_day)]
        assert g["Data"].max() == r.survey_date
        assert np.isclose(g.loc[g["Data"].idxmax(), "Mediana"], r.expected)


def test_no_look_ahead_when_post_meeting_data_are_corrupted(meetings, focus, panel_and_table):
    """Inject absurd expectations dated on/after each meeting's first day:
    the surprises must not change at all."""
    _, t = panel_and_table
    fake = []
    for r in t.itertuples():
        for d in [r.first_day, r.decision_date, r.decision_date + pd.Timedelta(days=1)]:
            fake.append(dict(Indicador="Selic", Data=d, Reuniao=r.reuniao, Media=99.0,
                             Mediana=99.0, DesvioPadrao=0.0, Minimo=99.0, Maximo=99.0,
                             numeroRespondentes=1, baseCalculo=0))
    corrupted = pd.concat([focus, pd.DataFrame(fake)], ignore_index=True)
    t2 = build_meeting_surprises(meetings, corrupted)
    pd.testing.assert_series_equal(t["surprise"], t2["surprise"])


def test_synthetic_example_picks_correct_survey():
    meetings = pd.DataFrame({"meeting": [1, 2], "extraordinary": [False, False],
                             "decision_date": pd.to_datetime(["2020-02-05", "2020-03-18"]),
                             "target": [4.25, 3.75]})
    focus = pd.DataFrame({
        "Reuniao": ["R1/2020"] * 3 + ["R2/2020"] * 3,
        "Data": pd.to_datetime(["2020-01-31", "2020-02-03", "2020-02-04",
                                "2020-03-13", "2020-03-16", "2020-03-17"]),
        "Mediana": [4.50, 4.25, 9.99, 4.00, 4.00, 9.99],
        "baseCalculo": 0})
    t = build_meeting_surprises(meetings, focus, start="2020-01-01")
    # 2020-02-04 is the first meeting day: must be ignored
    assert list(t["survey_date"].dt.strftime("%Y-%m-%d")) == ["2020-02-03", "2020-03-16"]
    assert np.allclose(t["surprise"], [0.0, -0.25])


def test_meeting_labels(meetings):
    m = label_meetings(meetings)
    m = m[(m["year"] >= 2011) & (m["year"] <= 2026)]
    assert (m.groupby("year").size() == 8).all()
    assert m["reuniao"].is_unique


def test_decided_target_matches_sgs_daily_target(panel_and_table, sgs):
    _, t = panel_and_table
    d = sgs["selic_target"].set_index("date")["value"]
    for r in t.itertuples():
        # a few days after the decision (the new target can start after a holiday)
        after = d[d.index > r.decision_date + pd.Timedelta(days=4)]
        assert np.isclose(after.iloc[0], r.target), r.meeting


def test_surprise_count_and_grid(panel_and_table):
    _, t = panel_and_table
    nz = t[t["surprise"].abs() > 1e-9]
    assert len(t) == 127 and len(nz) == 21
    # Focus medians sit on the 25 bp grid in this sample, so surprises do too
    assert np.allclose((nz["surprise"] / 0.25).round(), nz["surprise"] / 0.25)


def test_monthly_aggregation(panel_and_table):
    p, t = panel_and_table
    m = monthly_shocks(t, "2011-03", "2026-12")
    assert np.isclose(m["surprise"].sum(), t["surprise"].sum())
    assert (m.loc[~m["meeting_month"], "surprise"] == 0).all()
    assert m["n_meetings"].sum() == len(t)
    assert p.loc[p.index < pd.Period("2011-03", "M"), "surprise"].isna().all()
