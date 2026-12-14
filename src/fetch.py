"""Download the inputs on your own computer (about a minute):

    pip install yfinance pandas
    python src/fetch.py

- Kenneth French Data Library: Fama-French 5 factors (2x3) and the momentum factor, monthly, as published (zip of CSV).
- Yahoo Finance: monthly dividend-adjusted closes of the funds in FUNDS.
Writes data/raw/ff5.zip, data/raw/mom.zip and data/raw/funds.csv.
"""
from __future__ import annotations

import urllib.request
from pathlib import Path

import pandas as pd
import yfinance as yf

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
BASE = "https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/"
FILES = {"ff5.zip": "F-F_Research_Data_5_Factors_2x3_CSV.zip", "mom.zip": "F-F_Momentum_Factor_CSV.zip"}
FUNDS = ["FCNTX", "FMAGX", "DODGX", "VWNDX", "TRBCX", "AGTHX", "PRWCX", "FLPSX", "ARKK", "BRK-B",   # active managers
         "SPY", "IWN", "VUG", "MTUM"]                                                              # passive controls

if __name__ == "__main__":
    RAW.mkdir(parents=True, exist_ok=True)
    for name, f in FILES.items():
        req = urllib.request.Request(BASE + f, headers={"User-Agent": "Mozilla/5.0"})
        (RAW / name).write_bytes(urllib.request.urlopen(req, timeout=60).read())
        print("saved", name)
    px = yf.download(FUNDS, start="1994-12-01", interval="1mo", auto_adjust=True, progress=False)["Close"]
    px.index = pd.to_datetime(px.index).to_period("M")
    px.round(6).to_csv(RAW / "funds.csv")
    print("saved funds.csv", px.shape, px.index.min(), px.index.max())
