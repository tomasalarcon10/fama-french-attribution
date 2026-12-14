# Fama-French Attribution: Skill or Factor Exposure?

**Is a fund's return skill, or just exposure to factors you could buy cheaply?** This project regresses the monthly returns of ten well-known active managers on the Fama-French factors from Kenneth French's data library and separates each fund's return into two parts:

- what came from its exposure to the market, size, value, profitability, investment and momentum factors;
- what is left over: the alpha.

Four passive ETFs are run through the same regressions as controls.

All numbers come from `outputs/metrics.json`.

![Alpha by model](outputs/charts/alpha_by_model.png)

## Answer

The sample runs from January 1995 (or each fund's first month) to October 2026, the latest month in the French library. Returns are net of fees, so alpha is what the investor actually received.

1. **Most of the return is factor exposure.**
   - The ten active funds earned a median 10.2% a year over Treasury bills.
   - For the median fund, 89% of that excess return is explained by its factor exposures in the six-factor model (Fama-French five factors plus momentum).
   - The market factor alone accounts for most of it.
2. **Several apparent skills are factor tilts.**
   - **Berkshire Hathaway's** CAPM alpha of 5.4% a year falls to 2.2% (t = 0.90) once its value (HML 0.48) and profitability (RMW 0.27) tilts are counted.
   - **Fidelity Low-Priced Stock** goes from 2.1% to 0.7%: it is a small-cap fund (SMB 0.40).
   - **Dodge & Cox Stock** goes from 1.3% to -0.3%: it is a value fund (HML 0.34).
   - **Fidelity Contrafund** goes from 3.0% (t = 2.81) to 1.5% (t = 1.64): part of its edge was momentum (0.17) and profitability (0.19).
3. **Only two funds keep a significant alpha.**
   - The two are American Funds Growth Fund of America (2.1% a year, t = 2.18) and T. Rowe Price Capital Appreciation (2.2%, t = 2.61).
   - Both survive a bootstrap test of luck (p = 0.011 and 0.010) and a Benjamini-Hochberg correction for testing ten funds at once.
   - Growth Fund of America's alpha came almost entirely before 2011: 3.5% a year in 1995-2010, 0.2% since.
4. **Some losers are significant too.**
   - Fidelity Magellan's alpha is -1.9% a year (t = -1.62, bootstrap p = 0.043).
   - It is negative in both halves of the sample: -2.1% before 2011 and -2.7% since.
5. **ARK Innovation's record is factor bets, not proven skill.**
   - Its six-factor alpha is 2.5% a year with t = 0.58.
   - It loads heavily on market (1.50), small caps (0.61), growth (HML -0.81) and unprofitable firms (RMW -1.05).
   - Its 36-month rolling alpha has swung between -15% and +14% a year.
6. **The controls behave as they should.** These are sanity checks that the method works:
   - SPY has a market beta of 0.99, R² 0.99 and alpha near zero.
   - The small-value ETF loads on size (0.83) and value (0.38).
   - The growth ETF loads negatively on value (-0.26).
   - The momentum ETF loads on momentum (0.45).
   - The small-value ETF shows a significant -1.5% alpha. That is the known cost of tracking a Russell index at its yearly reconstitution, plus fees.

| Ticker | Fund | Period | Excess return / yr | CAPM alpha / yr (t) | Six-factor alpha / yr (t) | R² | Bootstrap p |
|---|---|---|---|---|---|---|---|
| FCNTX | Fidelity Contrafund | 1995-01 to 2026-10 | 11.3% | 3.0% (2.81) | 1.5% (1.64) | 0.90 | 0.077 |
| FMAGX | Fidelity Magellan | 1995-01 to 2026-10 | 8.1% | -1.8% (-1.55) | -1.9% (-1.62) | 0.92 | 0.043 |
| DODGX | Dodge & Cox Stock | 1995-01 to 2026-10 | 10.0% | 1.3% (0.67) | -0.3% (-0.31) | 0.92 | 0.762 |
| VWNDX | Vanguard Windsor | 1995-01 to 2026-10 | 8.6% | -0.5% (-0.27) | -1.4% (-1.50) | 0.92 | 0.136 |
| TRBCX | T. Rowe Price Blue Chip Growth | 1995-01 to 2026-10 | 10.1% | 0.3% (0.23) | 0.9% (0.97) | 0.93 | 0.308 |
| AGTHX | American Funds Growth Fund of America | 1995-01 to 2026-10 | 10.4% | 0.7% (0.63) | 2.1% (2.18) | 0.94 | 0.011 |
| PRWCX | T. Rowe Price Capital Appreciation | 1995-01 to 2026-10 | 8.7% | 3.3% (2.49) | 2.2% (2.61) | 0.81 | 0.010 |
| FLPSX | Fidelity Low-Priced Stock | 1995-01 to 2026-10 | 10.2% | 2.1% (1.13) | 0.7% (0.64) | 0.91 | 0.498 |
| ARKK | ARK Innovation ETF | 2014-11 to 2026-10 | 16.7% | -4.4% (-0.54) | 2.5% (0.58) | 0.79 | 0.609 |
| BRK-B | Berkshire Hathaway (B shares) | 1996-06 to 2026-10 | 10.3% | 5.4% (1.87) | 2.2% (0.90) | 0.40 | 0.446 |
| SPY | SPDR S&P 500 ETF (control) | 1995-01 to 2026-10 | 9.3% | 0.3% (0.69) | -0.2% (-0.75) | 0.99 | |
| IWN | iShares Russell 2000 Value (control) | 2000-08 to 2026-10 | 9.0% | 0.7% (0.27) | -1.5% (-2.67) | 0.98 | |
| VUG | Vanguard Growth ETF (control) | 2004-02 to 2026-10 | 11.0% | 0.7% (0.60) | 0.4% (0.73) | 0.97 | |
| MTUM | iShares MSCI USA Momentum (control) | 2013-05 to 2026-10 | 13.5% | 1.5% (0.70) | -1.1% (-0.74) | 0.89 | |

*t-statistics use Newey-West standard errors with 6 lags. The bootstrap p-value is two-sided, from 5,000 resamples.*

![Return decomposition](outputs/charts/return_decomposition.png)

![Rolling alpha](outputs/charts/rolling_alpha.png)

![Loadings in 3D](outputs/charts/loadings_3d.png)

## Method

- **Unit of analysis.** Funds, not companies, so the 85-company stock universe used in other projects does not apply. The ten active funds are large, long-lived US equity managers, plus ARK Innovation and Berkshire Hathaway as two famous styles. The four passive ETFs are controls with known exposures.
- **Data.**
  - Monthly dividend-adjusted closes from Yahoo Finance. For mutual funds this is the NAV after expenses, so returns are net of fees.
  - From Kenneth French's library: the Fama-French five factors (2x3) and the momentum factor, monthly, with the one-month T-bill rate.
- **Regressions.** For each fund, the monthly excess return is regressed on five factor sets:
  - CAPM (market);
  - Fama-French 3 (adds size and value);
  - Carhart (adds momentum to the three);
  - Fama-French 5 (adds profitability and investment to the three);
  - the main model: Fama-French 5 plus momentum.

  Standard errors are Newey-West with 6 lags. Annual figures are monthly values times 12.
- **Decomposition.** Each factor's contribution is the fund's beta times the average factor return over the fund's own sample. With OLS and an intercept, alpha plus these contributions equals the fund's average excess return exactly.
- **Luck vs skill.**
  - Following Fama and French (2010), the fund's estimated alpha is removed from its returns, so the true alpha is zero by construction.
  - Months are resampled with replacement 5,000 times and the model is refitted each time.
  - The p-value is the share of resamples whose absolute alpha t-statistic is at least the real one.
  - The Benjamini-Hochberg procedure then controls the false discovery rate at 10% across the ten active funds.
- **Stability.** The alpha is also estimated over rolling 36-month windows and separately for 1995-2010 and 2011-2026.

## Checks

- `tests/test_attribution.py` (pytest, 5 tests):
  - the OLS and Newey-West standard errors match statsmodels;
  - the contributions add up to the average return;
  - a known alpha and beta are recovered from simulated data;
  - Benjamini-Hochberg is correct on small examples;
  - the headline claims match `outputs/metrics.json`.
- `tests/parity_test.js` (Node + Playwright) checks that `app/engine.js` reproduces 140 regressions: 14 funds, 5 models, full sample and 2015-2024. That is 2,996 values, with a worst relative gap of 1.1e-13. It then opens the built page in Chromium, picks ARKK and the three-factor model, and checks the alpha shown.

## Limits

- **Survivorship bias.** All ten funds still exist and are well known, which biases the set towards winners. A study of all funds would find lower average alphas.
- **Missing factors.** The six factors do not include quality, low volatility or industry tilts, so some "alpha" may be exposure to factors outside the model.
- **Factor costs.** French's factors are paper portfolios with no trading costs or fees, while the funds' returns are net of both. This tilts the comparison against the funds by roughly their expense ratios.
- **Berkshire is not a fund.** It is a company whose returns reflect operating businesses as well as investments. Its R² of 0.40 shows how much the factors miss.
- This is a statistical description of past returns, not investment advice.

## Run it

```bash
pip install -r requirements.txt
python src/fetch.py               # French factors and fund prices into data/raw (not committed; about a minute)
python src/run.py                 # regressions, bootstrap, charts, app (about 15 seconds)
python -m pytest -q tests
python -m playwright install chromium && node tests/parity_test.js
```

The interactive app is `outputs/attribution.html`, a single file that you open in a browser. Choose any fund, factor model and date window, and it reruns the regression with Newey-West errors in the browser. It shows:

- the alpha and its t-statistic;
- the return decomposition;
- the factor loadings.

| Path | What it holds |
|---|---|
| `src/fetch.py` | Downloads the French factor files and the fund prices |
| `src/attribution.py` | French CSV parser, OLS with Newey-West errors, bootstrap, rolling alpha, Benjamini-Hochberg |
| `src/run.py` | Pipeline, metrics, app build |
| `src/charts.py` | Plotly charts (PNG and HTML in `outputs/charts`) |
| `app/engine.js`, `app/index.html` | JavaScript twin of the regression and the app page |
| `outputs/` | Metrics, rolling alphas, app data, app, charts |

## Development process and use of AI

I built this with Claude (Anthropic) as a pair programmer. I chose the question and the funds, and I ran the data download on my own computer. Claude helped write the regression code, the JavaScript twin, the tests and the charts.

Checking the output led to three changes:

- **Parity data at full precision.** The parity test caught a gap from rounding the data sent to the app, so the app now receives unrounded values.
- **Correct headline claim.** The claim that adding factors lowers alpha holds for specific funds, not for the median fund. The README now states it fund by fund.
- **Passive alpha explained.** The negative alpha of the small-value ETF is attributed to index reconstitution and fees, not to the method.

## Sources

- Kenneth R. French Data Library, Fama/French 5 Factors (2x3) and Momentum Factor, monthly: https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library.html
- Fund and ETF prices: Yahoo Finance via yfinance, https://github.com/ranaroussi/yfinance
- Fama, E. F. and French, K. R. (1993). Common risk factors in the returns on stocks and bonds. Journal of Financial Economics 33(1).
- Carhart, M. M. (1997). On persistence in mutual fund performance. Journal of Finance 52(1).
- Fama, E. F. and French, K. R. (2010). Luck versus skill in the cross-section of mutual fund returns. Journal of Finance 65(5).
- Fama, E. F. and French, K. R. (2015). A five-factor asset pricing model. Journal of Financial Economics 116(1).
- Newey, W. K. and West, K. D. (1987). A simple, positive semi-definite, heteroskedasticity and autocorrelation consistent covariance matrix. Econometrica 55(3).
- Benjamini, Y. and Hochberg, Y. (1995). Controlling the false discovery rate. Journal of the Royal Statistical Society B 57(1).
