import json
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import attribution as A  # noqa: E402


def test_ols_matches_statsmodels_newey_west():
    sm = pytest.importorskip("statsmodels.api")
    rng = np.random.default_rng(0)
    X = rng.normal(size=(240, 3)) / 20
    e = np.convolve(rng.normal(size=245), [1, 0.5, 0.3], "valid")[:240] / 100
    y = 0.002 + X @ [1.0, 0.3, -0.2] + e
    o = A.ols(y, X, lags=6)
    r = sm.OLS(y, sm.add_constant(X)).fit(cov_type="HAC", cov_kwds={"maxlags": 6, "use_correction": False})
    assert np.allclose(o["b"], r.params) and np.allclose(o["se"], r.bse, rtol=1e-8)


def test_contributions_add_up():
    rng = np.random.default_rng(1)
    X = rng.normal(0.005, 0.04, size=(120, 2))
    y = 0.001 + X @ [0.9, 0.4] + rng.normal(0, 0.01, 120)
    o = A.ols(y, X)
    assert o["b"][0] + o["b"][1:] @ X.mean(0) == pytest.approx(y.mean())


def test_recovers_known_alpha():
    rng = np.random.default_rng(2)
    X = rng.normal(0.005, 0.045, size=(600, 1))
    y = 0.004 + 1.2 * X[:, 0] + rng.normal(0, 0.005, 600)
    o = A.ols(y, X)
    assert o["b"][0] == pytest.approx(0.004, abs=0.0005) and o["b"][1] == pytest.approx(1.2, abs=0.02)


def test_benjamini_hochberg():
    assert A.bh([0.001, 0.02, 0.03, 0.5], q=0.1) == [True, True, True, False]
    assert A.bh([0.2, 0.5], q=0.1) == [False, False]


def test_headline_claims():
    m = json.loads((ROOT / "outputs" / "metrics.json").read_text())
    r = m["results"]
    assert abs(r["SPY"]["CAPM"]["betas"]["Mkt-RF"] - 1) < 0.05 and r["SPY"]["CAPM"]["r2"] > 0.95
    assert r["IWN"][A.MAIN]["betas"]["SMB"] > 0.5 and r["IWN"][A.MAIN]["betas"]["HML"] > 0.2
    assert r["VUG"][A.MAIN]["betas"]["HML"] < 0
    assert r["MTUM"][A.MAIN]["betas"]["Mom"] > 0.1
    for k in ("BRK-B", "FLPSX", "DODGX", "FCNTX"):                    # factor exposure explains part of the CAPM alpha
        assert r[k][A.MAIN]["alpha_ann"] < r[k]["CAPM"]["alpha_ann"]
    assert set(m["significant_after_bh"]) <= set(m["significant_nw_5pct"])
