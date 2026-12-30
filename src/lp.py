"""Local projections (Jorda, 2005) with HAC inference, and an LP-IV cumulative
multiplier (Jorda and Taylor, 2025) used for the BCB replication."""
from __future__ import annotations

import numpy as np
import pandas as pd
import statsmodels.api as sm

from .config import N_LAGS, SAMPLE_START

Z68, Z90 = 0.994457883, 1.644853627
BASE_CONTROLS = ("d_selic", "ipca", "dl_ibc")


def design(p: pd.DataFrame, y: str, shocks: list[str], h: int, end: str,
           start: str = SAMPLE_START, n_lags: int = N_LAGS, shock_lags: int = 0,
           regime_dummies: bool = False, exclude: pd.Series | None = None,
           month_dummies: bool = True, pretrend: bool = False):
    """Return (Y, X) for horizon h. An observation t is kept only if t+h <= end.

    pretrend=True adds the 12-month pre-shock changes y_{t-1}-y_{t-13} and
    i_{t-1}-i_{t-13} (post-hoc robustness R9)."""
    end_p = pd.Period(end, "M")
    yy = p[y].where(p.index <= end_p)            # outcome data stop at `end`
    dep = (yy.shift(-h) - yy.shift(1)).rename("dep")
    X = pd.DataFrame(index=p.index)
    for s in shocks:
        X[s] = p[s]
    for s in shocks:
        for l in range(1, shock_lags + 1):
            X[f"{s}_L{l}"] = p[s].shift(l)
    dy = yy.diff()
    for l in range(1, n_lags + 1):
        X[f"dy_L{l}"] = dy.shift(l)
        for c in BASE_CONTROLS:
            X[f"{c}_L{l}"] = p[c].shift(l)
    if pretrend:
        X["y_pre12"] = yy.shift(1) - yy.shift(13)
        X["selic_pre12"] = p["selic_pre12"]
    if month_dummies:
        mon = pd.Series(p.index.month, index=p.index)
        for m in range(2, 13):
            X[f"m{m}"] = (mon == m).astype(float)
    if regime_dummies:
        t = p.index
        X["post_tph"] = np.array([(tt + h) >= pd.Period("2025-01", "M") for tt in t], float)
        X["post_tm1"] = np.array([(tt - 1) >= pd.Period("2025-01", "M") for tt in t], float)
    X = sm.add_constant(X, has_constant="add")
    keep = dep.notna() & X.notna().all(axis=1) & (p.index >= pd.Period(start, "M"))
    if exclude is not None:
        keep &= ~exclude.reindex(p.index).fillna(False).astype(bool)
    Y, X = dep[keep], X[keep]
    # drop columns with no variation (e.g. a regime dummy that is all zero)
    const = [c for c in X.columns if c != "const" and X[c].nunique() <= 1]
    X = X.drop(columns=const)
    return Y, X


def lp(p: pd.DataFrame, y: str, shock: str | list[str], horizons, end: str,
       hac: bool = True, **kw) -> pd.DataFrame:
    shocks = [shock] if isinstance(shock, str) else list(shock)
    rows = []
    for h in horizons:
        Y, X = design(p, y, shocks, h, end, **kw)
        if hac:
            res = sm.OLS(Y, X).fit(cov_type="HAC", cov_kwds={"maxlags": h + 1})
        else:
            res = sm.OLS(Y, X).fit(cov_type="HC1")
        for s in shocks:
            if s not in X.columns:
                continue
            rows.append(dict(outcome=y, shock=s, h=h, beta=res.params[s], se=res.bse[s],
                             pval=res.pvalues[s], n=int(res.nobs),
                             n_nonzero=int((X[s].abs() > 1e-9).sum()),
                             first=str(Y.index.min()), last=str(Y.index.max())))
    return pd.DataFrame(rows)


def add_bands(df: pd.DataFrame, scale: float = 1.0) -> pd.DataFrame:
    out = df.copy()
    out["irf"] = out["beta"] * scale
    out["se_s"] = out["se"] * abs(scale)
    for z, tag in [(Z68, "68"), (Z90, "90")]:
        out[f"lo{tag}"] = out["irf"] - z * out["se_s"]
        out[f"hi{tag}"] = out["irf"] + z * out["se_s"]
    out["mde80_5pct"] = (1.959963985 + 0.841621234) * out["se_s"]
    return out


def ols_beta(Y: np.ndarray, X: np.ndarray, col: int = 1) -> float:
    """Fast OLS coefficient, used in the permutation placebo."""
    b, *_ = np.linalg.lstsq(X, Y, rcond=None)
    return float(b[col])


# ----------------------------------------------------------------------------- LP-IV
def stl_adjust(s: pd.Series) -> pd.Series:
    """Seasonally adjust a monthly series with STL (robust, period 12). Two-sided
    filter, used only in a post-hoc replication sensitivity check."""
    from statsmodels.tsa.seasonal import STL

    x = s.dropna()
    res = STL(x.to_numpy(), period=12, robust=True).fit()
    return pd.Series(x.to_numpy() - res.seasonal, index=x.index).reindex(s.index)


def lp_iv_multiplier(p: pd.DataFrame, y: str, h: int, end: str, rate: str = "selic_avg",
                     instrument: str = "surprise", start: str = SAMPLE_START,
                     n_lags: int = N_LAGS, sa: str = "dummies", controls: str = "diff"):
    """Cumulative multiplier m_h: sum_{j<=h}(y_{t+j}-y_{t-1}) on sum_{j<=h}(i_{t+j}-i_{t-1}),
    with i instrumented by the surprise. Returns dict with HC1 and HAC standard errors.

    sa='dummies' (pre-registered) uses month-of-t dummies; sa='stl' seasonally adjusts
    y with STL first. controls='diff' (pre-registered) uses lags of changes;
    controls='levels' uses lags of the Selic level, log IBC-Br and y in levels,
    closer to the BCB box's description."""
    from linearmodels.iv import IV2SLS

    end_p = pd.Period(end, "M")
    ysrc = p[y].where(p.index <= end_p)
    yy = stl_adjust(ysrc) if sa == "stl" else ysrc
    ii = p[rate].where(p.index <= end_p)
    dep = sum(yy.shift(-j) - yy.shift(1) for j in range(h + 1))
    endo = sum(ii.shift(-j) - ii.shift(1) for j in range(h + 1))
    X = pd.DataFrame(index=p.index)
    dy = yy.diff()
    for l in range(1, n_lags + 1):
        if controls == "levels":
            X[f"y_L{l}"] = yy.shift(l)
            X[f"selic_L{l}"] = p[rate].shift(l)
            X[f"l_ibc_L{l}"] = p["l_ibc"].shift(l)
        else:
            X[f"dy_L{l}"] = dy.shift(l)
            X[f"d_selic_L{l}"] = p["d_selic"].shift(l)
            X[f"dl_ibc_L{l}"] = p["dl_ibc"].shift(l)
    if sa == "dummies":
        mon = pd.Series(p.index.month, index=p.index)
        for m in range(2, 13):
            X[f"m{m}"] = (mon == m).astype(float)
    X = sm.add_constant(X, has_constant="add")
    df = pd.concat([dep.rename("dep"), endo.rename("endo"), p[instrument].rename("z"), X], axis=1)
    df = df[(df.index >= pd.Period(start, "M"))].dropna()
    exog = df[X.columns]
    out = {}
    for cov, kw in [("hc1", dict(cov_type="robust")),
                    ("hac", dict(cov_type="kernel", kernel="bartlett", bandwidth=h + 1))]:
        r = IV2SLS(df["dep"], exog, df[["endo"]], df[["z"]]).fit(**kw)
        out[f"m_{cov}"] = float(r.params["endo"])
        out[f"se_{cov}"] = float(r.std_errors["endo"])
    fs = sm.OLS(df["endo"], pd.concat([df[["z"]], exog], axis=1)).fit(cov_type="HC1")
    out["first_stage_coef"] = float(fs.params["z"])
    out["first_stage_F_robust"] = float(fs.tvalues["z"] ** 2)
    out["n"] = int(len(df))
    out["h"] = h
    out["outcome"] = y
    out["sa"], out["controls"] = sa, controls
    return out
