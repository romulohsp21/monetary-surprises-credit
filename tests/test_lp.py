"""Local projection machinery, checked on SIMULATED data (test-only, never used in results)."""
import numpy as np
import pandas as pd

from src import lp as L


def _simulated_panel(seed=0, n=400, beta=2.0):
    rng = np.random.default_rng(seed)
    idx = pd.period_range("1990-01", periods=n, freq="M")
    s = np.where(rng.random(n) < 0.15, rng.choice([-0.25, 0.25], n), 0.0)
    # y responds to the shock with a permanent step of size beta*s after one month
    e = rng.normal(0, 0.1, n)
    y = np.cumsum(e) + beta * np.concatenate([[0.0], np.cumsum(s)[:-1]])
    p = pd.DataFrame({"y": y, "surprise": s, "d_selic": rng.normal(0, 0.1, n),
                      "ipca": rng.normal(0.4, 0.2, n), "dl_ibc": rng.normal(0, 0.5, n)},
                     index=idx)
    p.index.name = "month"
    return p


def test_lp_recovers_known_response():
    """Average over 20 simulated samples: unbiased for the true step response."""
    betas = []
    for seed in range(20):
        p = _simulated_panel(seed=seed)
        r = L.lp(p, "y", "surprise", [0, 1, 6, 12], end="2023-04", start="1990-06")
        betas.append(r.set_index("h")["beta"])
    b = pd.concat(betas, axis=1).mean(axis=1)
    assert abs(b[0]) < 0.1            # no effect on impact
    for h in [1, 6, 12]:
        assert abs(b[h] - 2.0) < 0.25


def test_outcomes_never_pass_sample_end():
    p = _simulated_panel()
    for h in [0, 5, 24]:
        Y, X = L.design(p, "y", ["surprise"], h, end="2010-12", start="1990-06")
        assert (Y.index + h).max() <= pd.Period("2010-12", "M")


def test_bands_and_scaling():
    df = pd.DataFrame({"beta": [4.0], "se": [2.0]})
    out = L.add_bands(df, scale=0.25)
    assert np.isclose(out["irf"].iloc[0], 1.0)
    assert np.isclose(out["hi90"].iloc[0] - out["irf"].iloc[0], 1.644853627 * 0.5)
    assert np.isclose(out["mde80_5pct"].iloc[0], (1.959963985 + 0.841621234) * 0.5)


def test_placebo_lead_has_no_effect_in_simulation():
    p = _simulated_panel(seed=3)
    p["lead"] = p["surprise"].shift(-12)
    r = L.lp(p, "y", "lead", [3, 6], end="2023-04", start="1990-06")
    assert (r["pval"] > 0.01).all()
