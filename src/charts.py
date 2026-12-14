"""README charts: PNG (kaleido) and interactive HTML."""
from __future__ import annotations

from pathlib import Path

import plotly.graph_objects as go

import attribution as A

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs" / "charts"
INK, MUTED, GRID = "#1F2430", "#5B6475", "#E3E7EE"
TEAL, ORANGE, RED, LIGHT = "#00798C", "#D9822B", "#B3412E", "#7FB8C2"
FCOL = {"Mkt-RF": INK, "SMB": "#4B6FB5", "HML": ORANGE, "RMW": "#5E9E4A", "CMA": "#8A6BBE", "Mom": LIGHT}


def style(fig, title, subtitle=None, h=560, w=1000):
    t = f"<b>{title}</b>" + (f"<br><span style='font-size:13px;color:{MUTED}'>{subtitle}</span>" if subtitle else "")
    fig.update_layout(title=dict(text=t, x=0.01, xanchor="left", y=0.96), font=dict(family="Calibri, Carlito, Arial", size=14, color=INK),
                      paper_bgcolor="white", plot_bgcolor="white", height=h, width=w, margin=dict(l=70, r=30, t=100, b=60))
    fig.update_xaxes(gridcolor=GRID, zerolinecolor="#B8BFCC", linecolor=GRID)
    fig.update_yaxes(gridcolor=GRID, zerolinecolor="#B8BFCC", linecolor=GRID)
    return fig


def save(fig, name):
    OUT.mkdir(parents=True, exist_ok=True)
    fig.write_html(OUT / f"{name}.html", include_plotlyjs="cdn")
    fig.write_image(OUT / f"{name}.png", scale=2)


def alpha_by_model(s):
    funds = list(s["funds"])
    fig = go.Figure()
    for m, c in (("CAPM", ORANGE), ("FF3", LIGHT), (A.MAIN, TEAL)):
        r = [s["results"][k][m] for k in funds]
        fig.add_trace(go.Scatter(y=funds, x=[x["alpha_ann"] * 100 for x in r], mode="markers", name=f"{m} alpha",
                                 marker=dict(size=12 if m == A.MAIN else 9, color=c, line=dict(color="white", width=1)),
                                 error_x=dict(type="data", array=[1.96 * x["alpha_ann"] / x["alpha_t"] * 100 if x["alpha_t"] else 0 for x in r], color=c, thickness=1.2, width=0) if m == A.MAIN else None))
    fig.add_vline(x=0, line=dict(color=INK, width=1))
    fig.update_xaxes(title="Alpha (% per year)"); fig.update_yaxes(autorange="reversed")
    fig.update_layout(legend=dict(orientation="h", y=1.06))
    style(fig, "Alpha shrinks as factors are added", f"Annualized alpha by model; bars are 95% Newey-West intervals for {A.MAIN}", h=620)
    save(fig, "alpha_by_model")


def decomposition(s):
    funds = list(s["funds"])
    fig = go.Figure()
    for fac in A.MODELS[A.MAIN]:
        fig.add_trace(go.Bar(y=funds, x=[s["results"][k][A.MAIN]["contrib_ann"][fac] * 100 for k in funds], orientation="h", name=fac, marker_color=FCOL[fac]))
    fig.add_trace(go.Bar(y=funds, x=[s["results"][k][A.MAIN]["alpha_ann"] * 100 for k in funds], orientation="h", name="Alpha", marker_color=RED))
    fig.add_trace(go.Scatter(y=funds, x=[s["results"][k][A.MAIN]["excess_return_ann"] * 100 for k in funds], mode="markers", name="Total excess return",
                             marker=dict(symbol="diamond", size=10, color="white", line=dict(color=INK, width=2))))
    fig.update_layout(barmode="relative", legend=dict(orientation="h", y=1.07))
    fig.update_xaxes(title="% per year over the T-bill"); fig.update_yaxes(autorange="reversed")
    style(fig, "Where each fund's return came from", f"Beta times factor average, plus alpha ({A.MAIN}); the pieces add up to the diamond", h=620)
    save(fig, "return_decomposition")


def rolling(roll, s):
    fig = go.Figure()
    for k, c in (("ARKK", RED), ("BRK-B", TEAL), ("FCNTX", ORANGE), ("SPY", INK)):
        if k in roll:
            fig.add_trace(go.Scatter(x=[x[0] for x in roll[k]], y=[x[1] * 100 for x in roll[k]], mode="lines", name=f"{k} ({s['funds'][k]['name']})", line=dict(color=c, width=2)))
    fig.add_hline(y=0, line=dict(color=MUTED, width=1))
    fig.update_yaxes(title="36-month alpha (% per year)")
    fig.update_layout(legend=dict(orientation="h", y=1.07))
    style(fig, "Alpha is not stable", f"Rolling 36-month {A.MAIN} alpha", h=480)
    save(fig, "rolling_alpha")


def loadings3d(s):
    funds = list(s["funds"])
    r = [s["results"][k][A.MAIN] for k in funds]
    fig = go.Figure(go.Scatter3d(x=[x["betas"]["SMB"] for x in r], y=[x["betas"]["HML"] for x in r], z=[x["betas"]["Mom"] for x in r], mode="markers+text",
                                 text=funds, textposition="top center",
                                 marker=dict(size=[8 + 2 * abs(x["alpha_t"]) for x in r], color=[x["alpha_ann"] * 100 for x in r],
                                             colorscale=[[0, RED], [0.5, "#F2F2F2"], [1, TEAL]], cmid=0, colorbar=dict(title="Alpha %/yr", len=0.6), line=dict(color=INK, width=1))))
    fig.update_layout(scene=dict(xaxis_title="Size (SMB)", yaxis_title="Value (HML)", zaxis_title="Momentum", camera=dict(eye=dict(x=1.5, y=-1.5, z=0.8))))
    style(fig, "Fund styles in factor space", f"{A.MAIN} loadings; colour is alpha, size grows with |t|", h=700)
    save(fig, "loadings_3d")


def all_charts(s, roll):
    alpha_by_model(s); decomposition(s); rolling(roll, s); loadings3d(s)
