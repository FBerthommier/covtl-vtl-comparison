#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""CORRECTION — Figure 1 of the US-English linear-locus report:
regenerates fig1_le_grid.png so that the TWO /g/ HALF-LINES (gp = palatal,
front vowels ; gv = velar, back vowels) actually appear, together with their
data points, in all six panels.  The previous version plotted only /b/ and
/d/ points and lines: the /g/ groups were missing from every panel.

Data (authoritative, measured):
    download/ohman75/locus_equations_2x243_points.csv  (per-item measurements)
    download/ohman75/locus_equations_2x243.json         (fitted coefficients)
The fits are recomputed from the points and cross-checked against the JSON
(they must agree to machine precision with the tables of the report).

Model: strictly LINEAR locus equations  F2c = m*F2v + b  per group
(/b/, /d/, and /g/ split into the two half-lines gp and gv defined on
complementary vowel domains).  No S-shaped curve anywhere (retracted).
Output: work/locus_pdf/fig1_le_grid.png  (~1980 x 1560 px, RGBA-free).
"""
import json
import tempfile
from pathlib import Path
import numpy as np
import pandas as pd
from scipy import stats
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

BASE = Path(__file__).resolve().parents[1] / "data"
OUTDIR = Path(__file__).resolve().parents[1] / "docs" / "latex"
OUTDIR.mkdir(parents=True, exist_ok=True)
OUT = OUTDIR / "fig1_le_grid.png"

FRONT = {"i", "e", "E", "y", "2"}      # palatal /g/ domain (gp)
BACK = {"a", "O", "o", "u"}            # velar /g/ domain (gv)

COTES = {  # delta_t -> (x col suffix, y col suffix, conditioning vowel col)
    "+40": ("v2", "c2", "V2"),
    "0": ("v2", "center", "V2"),
    "-40": ("v1", "c1", "V1"),
}
CHAINS = [("covtl", "COVTL"), ("vtl", "VTL")]
DTS = [("+40", "CV onset"), ("0", "closure center"), ("-40", "VC mirror")]

COLORS = {"b": "#1f77b4", "d": "#ff7f0e", "gp": "#2ca02c", "gv": "#d62728"}
MARK = {"b": "o", "d": "^", "gp": "s", "gv": "D"}
LBLG = {"b": "/b/", "d": "/d/", "gp": "gp (/g/ front)", "gv": "gv (/g/ back)"}

pts = pd.read_csv(f"{BASE}/locus_equations_2x243_points.csv")
with open(f"{BASE}/locus_equations_2x243.json") as f:
    jdoc = json.load(f)
fits_json = {(d["chain"], d["delta_t_ms"], d["group"]): d
             for d in jdoc["fits"] if d["formant"] == "F2"}


def points_for(chain, dt, group):
    xk, yk, vk = COTES[dt]
    rows = pts[pts.chain == chain]
    xs, ys = [], []
    for _, r in rows.iterrows():
        v = r[vk]
        if group in ("gp", "gv"):
            if r["C"] != "g":
                continue
            g = "gp" if v in FRONT else "gv"
            if g != group:
                continue
        elif r["C"] != group:
            continue
        x, y = r["F2" + xk], r["F2" + yk]
        if np.isfinite(x) and np.isfinite(y):
            xs.append(float(x))
            ys.append(float(y))
    return np.array(xs), np.array(ys)


def fit_lin(x, y):
    if len(x) < 5 or np.ptp(x) < 1.0:
        return dict(n=len(x), slope=np.nan, intercept=np.nan, R2=np.nan, locus_hz=np.nan)
    lr = stats.linregress(x, y)
    f2l = lr.intercept / (1 - lr.slope) if abs(1 - lr.slope) > 1e-3 else np.nan
    if not (np.isfinite(f2l) and 250 <= f2l <= 3500):
        f2l = np.nan
    return dict(n=len(x), slope=lr.slope, intercept=lr.intercept,
                R2=lr.rvalue ** 2, locus_hz=f2l)


# ------------------------------------------------------------- verification
print("chain   dt   grp  n_csv  n_json   m_csv    m_json    match")
ok_all = True
recomputed = {}
for chain, _ in CHAINS:
    for dt, _ in DTS:
        for g in ("b", "d", "gp", "gv"):
            x, y = points_for(chain, dt, g)
            res = fit_lin(x, y)
            recomputed[(chain, dt, g)] = res
            j = fits_json.get((chain, dt, g))
            same = (j is not None and res["n"] == j["n"]
                    and abs(res["slope"] - j["slope"]) < 1e-9
                    and abs(res["R2"] - j["R2"]) < 1e-9)
            ok_all &= same
            print(f"{chain:7s} {dt:>4s} {g:3s} {res['n']:5d} "
                  f"{(j['n'] if j else -1):6d}  "
                  f"{res['slope']:.4f}  {(j['slope'] if j else float('nan')):.4f}   "
                  f"{'OK' if same else 'MISMATCH'}")
print("ALL FITS MATCH JSON:", ok_all)

# ------------------------------------------------------------------ figure
plt.rcParams.update({"font.family": "DejaVu Sans", "axes.unicode_minus": False})
fig, axes = plt.subplots(2, 3, figsize=(9.9, 7.8), dpi=200)

for ri, (chain, chain_lab) in enumerate(CHAINS):
    for ci, (dt, dt_lab) in enumerate(DTS):
        ax = axes[ri, ci]
        placed = []   # locus positions already drawn in this panel
        ax.set_title((f"$\\Delta t = {dt}$ ms ({dt_lab})" if ri == 0
                      else f"$\\Delta t = {dt}$ ms"), fontsize=9)
        # identity line, drawn over the full visible range later
        xs_all, ys_all = [], []
        for g in ("b", "d", "gp", "gv"):
            x, y = points_for(chain, dt, g)
            res = recomputed[(chain, dt, g)]
            ax.scatter(x, y, s=15, marker=MARK[g], color=COLORS[g],
                       alpha=0.7, edgecolor="white", linewidth=0.3, zorder=3)
            # fitted straight line over the group's own x-domain (half-lines!)
            if res["n"] >= 5 and np.isfinite(res["slope"]):
                pad = 0.04 * (x.max() - x.min() if len(x) > 1 else 200.0)
                xr = np.linspace(x.min() - pad, x.max() + pad, 60)
                lw = 2.2 if g in ("gp", "gv") else 1.6   # half-lines emphasized
                r2_txt = f"  R\u00b2={res['R2']:.2f}" if np.isfinite(res["R2"]) else ""
                ax.plot(xr, res["slope"] * xr + res["intercept"],
                        color=COLORS[g], lw=lw, zorder=4,
                        label=f"{LBLG[g]}: m={res['slope']:.2f}{r2_txt}  n={res['n']}")
                # locus marker on the identity (diamond), when defined;
                # colliding loci are displaced along the identity with a
                # dotted connector so every group stays visible
                if np.isfinite(res["locus_hz"]):
                    fl = res["locus_hz"]
                    dfl = 0.0
                    while any(abs(fl + dfl - p) < 55.0 for p in placed):
                        dfl += 70.0
                    if dfl > 0:
                        ax.plot([fl, fl + dfl], [fl, fl + dfl], color="0.15",
                                ls=":", lw=0.7, zorder=4.4)
                    ax.scatter([fl + dfl], [fl + dfl], marker="D",
                               s=86, facecolor="white", edgecolor="none",
                               zorder=4.5)          # white halo for contrast
                    ax.scatter([fl + dfl], [fl + dfl], marker="D",
                               s=46, facecolor=COLORS[g], edgecolor="black",
                               linewidth=0.7, zorder=5)
                    placed.append(fl + dfl)
            xs_all.extend(x)
            ys_all.extend(y)
        # identity line over the visible range (include extrapolated loci F_L)
        fls_all = [recomputed[(chain, dt, g)]["locus_hz"] for g in ("b", "d", "gp", "gv")]
        fls = [v for v in fls_all if np.isfinite(v)]
        if xs_all:
            xlo, xhi = min(xs_all), max(xs_all)
            ylo, yhi = min(ys_all), max(ys_all)
            lo = min([xlo, ylo] + fls)
            hi = max([xhi, yhi] + fls)
            m = 0.08 * (hi - lo)
            ax.set_xlim(lo - m, hi + m)
            ax.set_ylim(lo - m, hi + m)
            xr = np.linspace(*ax.get_xlim(), 10)
            ax.plot(xr, xr, color="0.55", ls="--", lw=1.0, zorder=1,
                    label="identity F2c = F2v")
        ax.grid(alpha=0.25, lw=0.4)
        ax.tick_params(labelsize=7)
        if ri == 1:
            ax.set_xlabel("Vowel target F2 (Hz)", fontsize=8.5)
        ax.set_ylabel(f"Consonantal F2 (Hz)\n{chain_lab} chain" if ci == 0
                      else (f"{chain_lab} chain" if False else None), fontsize=8.5)
        leg = ax.legend(fontsize=5.8, loc="upper left", framealpha=0.9,
                        handlelength=1.6, borderpad=0.4, labelspacing=0.25)
        leg.get_frame().set_linewidth(0.4)

fig.suptitle("Linear locus equations, F2 \u2014 nine-vowel corpus "
             "(2 chains \u00d7 243 items)", fontsize=11.5, y=0.985)
fig.text(0.5, 0.008,
         "/g/ is modeled by two half-lines: gp on front vowels {i, e, E, y, 2} "
         "and gv on back vowels {a, O, o, u};  diamond = locus frequency "
         "F_L = b/(1\u2212m) on the identity.",
         ha="center", fontsize=7.2, color="0.30")
fig.tight_layout(rect=(0.012, 0.022, 0.995, 0.965))
fig.savefig(OUT, dpi=200, facecolor="white")
print("saved", OUT)
