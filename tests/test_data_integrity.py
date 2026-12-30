"""Data integrity: coverage, units, and that the PF/PJ codes are what we think."""
import numpy as np
import pandas as pd

CREDIT = ["rate_total", "rate_pf", "rate_pj", "conc_total", "conc_pf", "conc_pj",
          "delinq_total", "delinq_pf", "delinq_pj"]


def test_monthly_coverage_without_gaps(panel_and_table):
    p, _ = panel_and_table
    w = p.loc[pd.Period("2011-03", "M"):pd.Period("2026-11", "M")]
    assert w[CREDIT + ["ipca", "selic_avg"]].notna().all().all()
    assert w["dl_ibc"].loc[:pd.Period("2026-10", "M")].notna().all()


def test_ranges(panel_and_table):
    p, _ = panel_and_table
    w = p.loc[pd.Period("2011-03", "M"):pd.Period("2026-11", "M")]
    for c in ["delinq_total", "delinq_pf", "delinq_pj"]:
        assert w[c].between(0.5, 15).all()
    for c in ["rate_total", "rate_pf", "rate_pj"]:
        assert w[c].between(5, 80).all()
    assert (w[["conc_total", "conc_pf", "conc_pj"]] > 0).all().all()
    assert w["selic_avg"].between(1.9, 15.1).all()


def test_pf_plus_pj_concessions_equal_total(panel_and_table):
    """Confirms that 20632/20633 are the PJ/PF split of 20631."""
    p, _ = panel_and_table
    w = p.loc[pd.Period("2011-03", "M"):pd.Period("2026-11", "M")]
    rel = (w["conc_pf"] + w["conc_pj"]) / w["conc_total"] - 1
    assert rel.abs().max() < 0.005


def test_totals_lie_between_pf_and_pj(panel_and_table):
    """A total ratio is a weighted average of its PF and PJ parts. This also checks
    the (counter-intuitive) SGS mapping 21083 = PJ and 21084 = PF for delinquency."""
    p, _ = panel_and_table
    w = p.loc[pd.Period("2011-03", "M"):pd.Period("2026-11", "M")]
    for tot, a, b in [("delinq_total", "delinq_pf", "delinq_pj"),
                      ("rate_total", "rate_pf", "rate_pj")]:
        lo = np.minimum(w[a], w[b]) - 0.011
        hi = np.maximum(w[a], w[b]) + 0.011
        assert ((w[tot] >= lo) & (w[tot] <= hi)).all(), tot
    # households pay more than firms, every month
    assert (w["rate_pf"] > w["rate_pj"]).all()


def test_long_term_groups_are_subsets(panel_and_table):
    p, _ = panel_and_table
    w = p.loc[pd.Period("2011-03", "M"):pd.Period("2025-12", "M")]
    assert (w["conc_pf_long"] < w["conc_free_pf"]).all()
    assert (w["conc_pj_long"] < w["conc_free_pj"]).all()
    assert (w["conc_pj_long_exrot"] < w["conc_pj_long"]).all()


def test_deflator_and_logs(panel_and_table):
    p, _ = panel_and_table
    assert np.isclose(p.loc[pd.Period("2024-12", "M"), "ipca_index"], 1.0)
    x = p.loc[pd.Period("2015-06", "M")]
    assert np.isclose(x["lconc_pf"], 100 * np.log(x["conc_pf"] / x["ipca_index"]))


def test_raw_cache_has_access_date():
    from src.config import RAW
    assert (RAW / "ACCESS_DATE.txt").exists()
