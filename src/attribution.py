"""Fama-French attribution of fund returns: is the return skill (alpha) or exposure to known factors?

Monthly excess returns are regressed on the market, size, value, profitability, investment and momentum factors from
Kenneth French's data library. Standard errors are Newey-West (6 lags). app/engine.js repeats ols() line by line;
tests/parity_test.js checks they agree.
"""
from __future__ import annotations

import io
import math
import re
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
LAGS = 6
MODELS = {
    "CAPM": ["Mkt-RF"],
    "FF3": ["Mkt-RF", "SMB", "HML"],
    "Carhart": ["Mkt-RF", "SMB", "HML", "Mom"],
    "FF5": ["Mkt-RF", "SMB", "HML", "RMW", "CMA"],
    "FF5+Mom": ["Mkt-RF", "SMB", "HML", "RMW", "CMA", "Mom"],
}
MAIN = "FF5+Mom"
ACTIVE = {"FCNTX": "Fidelity Contrafund", "FMAGX": "Fidelity Magellan", "DODGX": "Dodge & Cox Stock", "VWNDX": "Vanguard Windsor",
          "TRBCX": "T. Rowe Price Blue Chip Growth", "AGTHX": "American Funds Growth Fund of America", "PRWCX": "T. Rowe Price Capital Appreciation",
          "FLPSX": "Fidelity Low-Priced Stock", "ARKK": "ARK Innovation ETF", "BRK-B": "Berkshire Hathaway (B shares)"}
PASSIVE = {"SPY": "SPDR S&P 500 ETF", "IWN": "iShares Russell 2000 Value", "VUG": "Vanguard Growth ETF", "MTUM": "iShares MSCI USA Momentum"}


def read_french(path):
    """Monthly table of a Kenneth French CSV (zip): the first block of YYYYMM rows, in decimals."""
    with zipfile.ZipFile(path) as z:
        text = z.read(z.namelist()[0]).decode("latin-1")
    lines = text.splitlines()
    first = next(i for i, l in enumerate(lines) if re.match(r"^\s*\d{6}\s*,", l))
    header = [h.strip() for h in lines[first - 1].split(",")]
    rows = []
    for l in lines[first:]:
        if not re.match(r"^\s*\d{6}\s*,", l):
            break
        rows.append([c.strip() for c in l.split(",")])
    df = pd.DataFrame(rows, columns=["month"] + header[1:])
    df["month"] = pd.PeriodIndex(df["month"], freq="M")
    df = df.set_index("month").astype(float) / 100
    df.columns = [c.strip() for c in df.columns]
    return df


def load():
    ff = read_french(RAW / "ff5.zip")
    mom = read_french(RAW / "mom.zip")
    mom.columns = ["Mom"]
    f = ff.join(mom, how="inner")
    px = pd.read_csv(RAW / "funds.csv", index_col=0)
    px.index = pd.PeriodIndex(px.index, freq="M")
    ret = px.sort_index().pct_change()
    ret = ret.iloc[1:]
    last_full = f.index.max()
    ret = ret[ret.index <= last_full]
    return f, ret


def ols(y, X, lags=LAGS):
    """OLS with intercept; Newey-West (Bartlett) standard errors. X is n x k without the constant."""
    n = len(y)
    Z = np.column_stack([np.ones(n), X])
    ZtZ = Z.T @ Z
    inv = np.linalg.inv(ZtZ)
    b = inv @ Z.T @ y
    e = y - Z @ b
    S = (Z * e[:, None]).T @ (Z * e[:, None])
    for L in range(1, lags + 1):
        w = 1 - L / (lags + 1)
        G = (Z[L:] * e[L:, None]).T @ (Z[:-L] * e[:-L, None])
        S += w * (G + G.T)
    V = inv @ S @ inv
    se = np.sqrt(np.diag(V))
    r2 = 1 - (e @ e) / ((y - y.mean()) @ (y - y.mean()))
    return {"b": b, "se": se, "t": b / se, "r2": float(r2), "resid": e, "n": n}


def fit(f, ret, fund, model, start=None, end=None):
    d = pd.concat([ret[fund], f], axis=1, join="inner").dropna()
    if start is not None:
        d = d[(d.index >= pd.Period(start, "M")) & (d.index <= pd.Period(end, "M"))]
    y = (d[fund] - d["RF"]).to_numpy()
    X = d[MODELS[model]].to_numpy()
    o = ols(y, X)
    fac = MODELS[model]
    means = X.mean(0)
    return {
        "fund": fund, "model": model, "start": str(d.index.min()), "end": str(d.index.max()), "months": o["n"],
        "excess_return_ann": float(y.mean() * 12), "alpha_ann": float(o["b"][0] * 12), "alpha_t": float(o["t"][0]),
        "betas": dict(zip(fac, map(float, o["b"][1:]))), "beta_t": dict(zip(fac, map(float, o["t"][1:]))), "r2": o["r2"],
        "contrib_ann": dict(zip(fac, map(float, o["b"][1:] * means * 12))),
        "resid_vol_ann": float(o["resid"].std(ddof=len(fac) + 1) * math.sqrt(12)),
    }


def bootstrap_p(f, ret, fund, model=MAIN, reps=5000, seed=0):
    """Fama-French (2010) style: remove the fund's alpha, resample months with replacement, refit, and ask how often luck
    alone gives an alpha t-statistic at least as large in absolute value as the real one."""
    d = pd.concat([ret[fund], f], axis=1, join="inner").dropna()
    y = (d[fund] - d["RF"]).to_numpy()
    X = d[MODELS[model]].to_numpy()
    o = ols(y, X)
    y0 = y - o["b"][0]
    rng = np.random.default_rng(seed)
    n = len(y)
    Z = np.column_stack([np.ones(n), X])
    k = Z.shape[1]
    t_real = o["b"][0] / math.sqrt((o["resid"] @ o["resid"]) / (n - k) * np.linalg.inv(Z.T @ Z)[0, 0])   # iid t, same as the bootstrap
    hits = 0
    for _ in range(reps):
        i = rng.integers(0, n, n)
        Zi, yi = Z[i], y0[i]
        b, *_ = np.linalg.lstsq(Zi, yi, rcond=None)
        e = yi - Zi @ b
        inv = np.linalg.inv(Zi.T @ Zi)
        se0 = math.sqrt((e @ e) / (n - k) * inv[0, 0])
        hits += abs(b[0] / se0) >= abs(t_real)
    return hits / reps


def rolling_alpha(f, ret, fund, model=MAIN, window=36):
    d = pd.concat([ret[fund], f], axis=1, join="inner").dropna()
    y = (d[fund] - d["RF"]).to_numpy()
    X = d[MODELS[model]].to_numpy()
    out = []
    for i in range(window, len(d) + 1):
        o = ols(y[i - window:i], X[i - window:i])
        out.append((str(d.index[i - 1]), float(o["b"][0] * 12), float(o["b"][1])))
    return out


def bh(pvals, q=0.10):
    """Benjamini-Hochberg: which hypotheses are rejected at false discovery rate q."""
    order = np.argsort(pvals)
    m = len(pvals)
    k = 0
    for r, i in enumerate(order, 1):
        if pvals[i] <= q * r / m:
            k = r
    keep = set(order[:k].tolist())
    return [i in keep for i in range(m)]
