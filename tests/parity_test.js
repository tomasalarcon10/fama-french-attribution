// app/engine.js against src/attribution.py (outputs/parity_cases.json), then the built page in Chromium.
const fs = require("fs"), path = require("path");
const root = path.resolve(__dirname, "..");
eval(fs.readFileSync(path.join(root, "app/engine.js"), "utf8"));
const FF = globalThis.FF;
const D = JSON.parse(fs.readFileSync(path.join(root, "outputs/app_data.json"), "utf8"));
const cases = JSON.parse(fs.readFileSync(path.join(root, "outputs/parity_cases.json"), "utf8"));
let n = 0, bad = 0, worst = 0;
const cmp = (a, b, w) => {
  if (typeof b === "number") { n++; const d = Math.abs(a - b) / Math.max(1, Math.abs(b)); worst = Math.max(worst, d); if (!(d <= 1e-8)) { bad++; if (bad < 6) console.log("mismatch", w, a, b); } }
  else if (typeof b === "object" && b !== null) for (const k of Object.keys(b)) cmp(a[k], b[k], w + "." + k);
  else { n++; if (a !== b) { bad++; if (bad < 6) console.log("mismatch", w, a, b); } }
};
cases.forEach(c => cmp(FF.fit(D, c.fund, c.model, c.start, c.end), c.res, c.fund + "/" + c.model));
console.log(`engine parity: ${cases.length} regressions, ${n} values, worst relative gap ${worst.toExponential(2)}, ${bad} mismatches`);
(async () => {
  const { chromium } = require("playwright");
  const b = await chromium.launch(process.env.BP ? { executablePath: process.env.BP } : {});
  const p = await b.newPage({ viewport: { width: 1400, height: 900 } });
  const errs = []; p.on("pageerror", e => errs.push(String(e)));
  if (process.env.PLOTLY_JS) await p.route(/cdnjs/, r => r.fulfill({ path: process.env.PLOTLY_JS, contentType: "text/javascript" }));
  await p.goto("file://" + path.join(root, "outputs/attribution.html"));
  await p.waitForTimeout(800);
  await p.selectOption("#fund", "ARKK"); await p.selectOption("#model", "FF3");
  await p.waitForTimeout(200);
  const shown = await p.$eval("#k1", e => e.textContent);
  const c = cases.find(x => x.fund === "ARKK" && x.model === "FF3" && x.start === x.res.start && x.end === x.res.end && x.res.months > 100);
  const want = (c.res.alpha_ann * 100).toFixed(2) + "%/yr";
  console.log(`browser: ARKK FF3 alpha shows ${shown}, Python ${want}; ${errs.length} page errors`);
  await b.close();
  const ok = bad === 0 && shown === want && errs.length === 0;
  console.log(ok ? "PASS" : "FAIL"); process.exit(ok ? 0 : 1);
})();
