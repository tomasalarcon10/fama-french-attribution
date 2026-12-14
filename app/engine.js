// JavaScript twin of src/attribution.py ols() and fit(); checked against Python by tests/parity_test.js.
(function () {
  function inv(M) {   // Gauss-Jordan with partial pivoting
    const n = M.length, A = M.map((r, i) => r.concat(r.map((_, j) => (i === j ? 1 : 0))));
    for (let c = 0; c < n; c++) {
      let p = c; for (let r = c + 1; r < n; r++) if (Math.abs(A[r][c]) > Math.abs(A[p][c])) p = r;
      [A[c], A[p]] = [A[p], A[c]];
      const d = A[c][c]; for (let j = 0; j < 2 * n; j++) A[c][j] /= d;
      for (let r = 0; r < n; r++) if (r !== c) { const f = A[r][c]; if (f) for (let j = 0; j < 2 * n; j++) A[r][j] -= f * A[c][j]; }
    }
    return A.map(r => r.slice(n));
  }
  const mm = (A, B) => A.map(r => B[0].map((_, j) => r.reduce((s, v, k) => s + v * B[k][j], 0)));
  const tr = A => A[0].map((_, j) => A.map(r => r[j]));
  function ols(y, X, lags) {
    const n = y.length, Z = X.map(r => [1].concat(r)), k = Z[0].length;
    const Zt = tr(Z), iZZ = inv(mm(Zt, Z));
    const b = mm(iZZ, mm(Zt, y.map(v => [v]))).map(r => r[0]);
    const e = Z.map((r, i) => y[i] - r.reduce((s, v, j) => s + v * b[j], 0));
    const U = Z.map((r, i) => r.map(v => v * e[i]));
    const S = Array.from({ length: k }, () => new Array(k).fill(0));
    for (let i = 0; i < n; i++) for (let a = 0; a < k; a++) for (let c = 0; c < k; c++) S[a][c] += U[i][a] * U[i][c];
    for (let L = 1; L <= lags; L++) {
      const w = 1 - L / (lags + 1);
      for (let i = L; i < n; i++) for (let a = 0; a < k; a++) for (let c = 0; c < k; c++) { const g = U[i][a] * U[i - L][c] + U[i - L][a] * U[i][c]; S[a][c] += w * g; }
    }
    const V = mm(mm(iZZ, S), iZZ), se = V.map((r, i) => Math.sqrt(r[i]));
    const ym = y.reduce((s, v) => s + v, 0) / n;
    const r2 = 1 - e.reduce((s, v) => s + v * v, 0) / y.reduce((s, v) => s + (v - ym) ** 2, 0);
    return { b, se, t: b.map((v, i) => v / se[i]), r2, resid: e, n };
  }
  function fit(D, fund, model, start, end) {
    const fac = D.models[model], y = [], X = [], months = [];
    D.months.forEach((m, i) => {
      const r = D.funds[fund].r[i];
      if (r === null || (start && (m < start || m > end))) return;
      if (fac.some(f => D.factors[f][i] === null) || D.factors.RF[i] === null) return;
      y.push(r - D.factors.RF[i]); X.push(fac.map(f => D.factors[f][i])); months.push(m);
    });
    const o = ols(y, X, D.lags), n = y.length;
    const means = fac.map((_, j) => X.reduce((s, r) => s + r[j], 0) / n);
    const ex = y.reduce((s, v) => s + v, 0) / n;
    const em = o.resid.reduce((s, v) => s + v, 0) / n;
    const rv = Math.sqrt(o.resid.reduce((s, v) => s + (v - em) ** 2, 0) / (n - fac.length - 1)) * Math.sqrt(12);
    const obj = (vals) => Object.fromEntries(fac.map((f, j) => [f, vals[j]]));
    return { fund, model, start: months[0], end: months[n - 1], months: n, excess_return_ann: ex * 12, alpha_ann: o.b[0] * 12, alpha_t: o.t[0],
      betas: obj(o.b.slice(1)), beta_t: obj(o.t.slice(1)), r2: o.r2, contrib_ann: obj(o.b.slice(1).map((v, j) => v * means[j] * 12)), resid_vol_ann: rv };
  }
  (typeof window !== "undefined" ? window : globalThis).FF = { ols, fit, inv };
})();
