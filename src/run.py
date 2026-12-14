"""Whole pipeline: python src/run.py"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

import attribution as A

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs"


def main():
    f, ret = A.load()
    funds = {**A.ACTIVE, **A.PASSIVE}
    funds = {k: v for k, v in funds.items() if k in ret.columns and ret[k].notna().sum() >= 36}
    res = {k: {m: A.fit(f, ret, k, m) for m in A.MODELS} for k in funds}
    active = [k for k in A.ACTIVE if k in funds]
    pv = [A.bootstrap_p(f, ret, k) for k in active]
    keep = A.bh(pv, 0.10)
    boot = {k: {"p_boot": p, "bh_10pct": bool(r)} for k, p, r in zip(active, pv, keep)}
    roll = {k: A.rolling_alpha(f, ret, k) for k in funds}
    main_ = {k: res[k][A.MAIN] for k in funds}
    act = [main_[k] for k in active]
    summary = {
        "factor_months": [str(f.index.min()), str(f.index.max())],
        "funds": {k: {"name": funds[k], "active": k in A.ACTIVE, **({"bootstrap": boot[k]} if k in boot else {})} for k in funds},
        "results": res,
        "active_median_alpha": {m: float(np.median([res[k][m]["alpha_ann"] for k in active])) for m in A.MODELS},
        "active_median_excess": float(np.median([res[k][A.MAIN]["excess_return_ann"] for k in active])),
        "active_share_of_excess_from_factors": float(np.median([1 - x["alpha_ann"] / x["excess_return_ann"] for x in act if x["excess_return_ann"] > 0])),
        "significant_nw_5pct": [k for k in active if abs(main_[k]["alpha_t"]) >= 1.96],
        "significant_after_bh": [k for k in active if boot[k]["bh_10pct"]],
    }
    summary["split_alpha"] = {k: {"1995-2010": A.fit(f, ret, k, A.MAIN, "1995-01", "2010-12")["alpha_ann"] if ret[k].loc[:"2010-12"].notna().sum() >= 60 else None,
                                  "2011-2026": A.fit(f, ret, k, A.MAIN, "2011-01", str(f.index.max()))["alpha_ann"]} for k in active}
    OUT.mkdir(exist_ok=True)
    (OUT / "metrics.json").write_text(json.dumps(summary, indent=1))
    (OUT / "rolling_alpha.json").write_text(json.dumps(roll))
    # app payload: aligned monthly data so the browser can refit any fund, model and window
    idx = f.index
    app = {"months": [str(p) for p in idx], "factors": {c: f[c].tolist() for c in f.columns},
           "funds": {k: {"name": funds[k], "active": k in A.ACTIVE, "r": [None if np.isnan(v) else float(v) for v in ret[k].reindex(idx).to_numpy()]} for k in funds},
           "models": A.MODELS, "lags": A.LAGS}
    (OUT / "app_data.json").write_text(json.dumps(app, separators=(",", ":")))
    cases = [{"fund": k, "model": m, "start": s, "end": e, "res": {x: y for x, y in A.fit(f, ret, k, m, s, e).items()}}
             for k in funds for m in A.MODELS for s, e in ((None, None), ("2015-01", "2024-12"))]
    for c in cases:
        if c["start"] is None:
            c["start"], c["end"] = c["res"]["start"], c["res"]["end"]
    (OUT / "parity_cases.json").write_text(json.dumps(cases))
    import charts
    charts.all_charts(summary, roll)
    html = (ROOT / "app" / "index.html").read_text(encoding="utf-8")
    js = (ROOT / "app" / "engine.js").read_text(encoding="utf-8")
    html = html.replace("/*ENGINE_JS*/", js).replace("/*DATA*/null", json.dumps(app, separators=(",", ":")))
    (OUT / "attribution.html").write_text(html, encoding="utf-8")
    for k in funds:
        r = main_[k]; c = res[k]["CAPM"]
        print(f"{k:6s} {r['start']}..{r['end']} n={r['months']:3d} ex={r['excess_return_ann']*100:6.2f} capm_a={c['alpha_ann']*100:6.2f} a={r['alpha_ann']*100:6.2f} t={r['alpha_t']:5.2f} r2={r['r2']:.2f} "
              + " ".join(f"{b}={v:.2f}" for b, v in r["betas"].items()) + (f" p={boot[k]['p_boot']:.3f}" if k in boot else ""))
    print({k: summary[k] for k in ("active_median_alpha", "active_median_excess", "active_share_of_excess_from_factors", "significant_nw_5pct", "significant_after_bh")})


if __name__ == "__main__":
    main()
