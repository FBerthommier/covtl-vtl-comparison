#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Reproducible generators for Figures 2 and 3 of the companion note
"The Value of More Vowels in Locus-Equation Analysis" (Nine_Vowels PDF).

fig2_coverage.png  — F2 vowel-target coverage (median V2 per vowel, per
                     chain) for the five- and nine-vowel corpora;
fig3_gp_gain.png   — identifiability of the /g/ front half-line gp
                     (COVTL chain, delta_t = +40 ms): 5-vowel corpus vs
                     9-vowel corpus.

Both are recomputed from the per-item measurement files
locus_equations_2x75_points.csv and locus_equations_2x243_points.csv
(cross-checked against the corresponding JSON fits), so the whole vowels
report is reproducible from data alone.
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

p75 = pd.read_csv(f"{BASE}/locus_equations_2x75_points.csv")
p9 = pd.read_csv(f"{BASE}/locus_equations_2x243_points.csv")

with open(f"{BASE}/locus_equations_2x75.json") as f:
    j75 = json.load(f)["fits"]
with open(f"{BASE}/locus_equations_2x243.json") as f:
    j9 = json.load(f)["fits"]


def get_fit(fits, **kw):
    for f in fits:
        if all(f[k] == v for k, v in kw.items()):
            return f
    raise KeyError(kw)


def gp_points(p, chain):
    """gp (/g/ front half-line) points at delta_t = +40 ms: (F2v2, F2c2)."""
    rows = p[(p.chain == chain) & (p.C == "g")]
    xs, ys = [], []
    for _, r in rows.iterrows():
        if r["V2"] not in {"i", "e", "E", "y", "2"}:
            continue
        x, y = r["F2v2"], r["F2c2"]
        if np.isfinite(x) and np.isfinite(y):
            xs.append(float(x))
            ys.append(float(y))
    return np.array(xs), np.array(ys)


# ----------------------------------------------------------------- fig 2
def fig2():
    fig, axes = plt.subplots(2, 1, figsize=(10.6, 5.4), dpi=200)
    specs = [("5-vowel corpus \u2014 75 items per chain", p75, "a"),
             ("9-vowel corpus \u2014 243 items per chain", p9, "b")]
    for ax, (title, p, tag) in zip(axes, specs):
        ax.set_title(title, fontsize=10.5)
        rows = [("VTL", "#ff7f0e", "vtl", 1.0), ("COVTL", "#1f77b4", "covtl", 0.0)]
        for lab, color, ch, ypos in rows:
            sub = p[p.chain == ch]
            meds = sub.groupby("V2")["F2v2"].median()
            xs, labs = [], []
            # merge labels whose anchors nearly coincide (<= 45 Hz)
            vals = sorted((float(v), k) for k, v in meds.items())
            grp, gx = [], None
            for v, k in vals:
                if gx is not None and v - gx[-1] <= 45.0:
                    grp.append(k)
                    gx.append(v)
                else:
                    if grp:
                        xs.append((np.mean(gx), " ".join(grp)))
                    grp, gx = [k], [v]
            if grp:
                xs.append((np.mean(gx), " ".join(grp)))
            for xv, lb in xs:
                ax.scatter([xv], [ypos], s=130, color=color, edgecolor="black",
                           linewidth=0.5, zorder=3)
                ax.annotate(lb, (xv, ypos), textcoords="offset points",
                            xytext=(0, 9 if ypos else -16), ha="center",
                            fontsize=8.5, fontweight="bold", color=color)
        ax.set_yticks([0.0, 1.0])
        ax.set_yticklabels(["COVTL", "VTL"], fontsize=9)
        ax.set_ylim(-0.55, 1.55)
        ax.set_xlim(450, 2450)
        ax.set_xticks(np.arange(500, 2501, 250))
        ax.grid(axis="x", alpha=0.3, lw=0.5)
        ax.tick_params(labelsize=8)
        ax.text(0.995, 0.06, f"({tag})", transform=ax.transAxes, ha="right",
                fontsize=9, color="0.35")
    axes[1].set_xlabel("Vowel target F2 (Hz)", fontsize=9.5)
    fig.suptitle("F2 vowel-target coverage: median V2 values per chain",
                 fontsize=12)
    fig.tight_layout(rect=(0.0, 0.0, 1.0, 0.955))
    fig.savefig(f"{OUTDIR}/fig2_coverage.png", dpi=200, facecolor="white")
    plt.close(fig)
    print("saved fig2_coverage.png")


# ----------------------------------------------------------------- fig 3
def fig3():
    x5, y5 = gp_points(p75, "covtl")
    x9, y9 = gp_points(p9, "covtl")
    f5 = get_fit(j75, chain="covtl", formant="F2", delta_t_ms="+40", group="gp")
    f9 = get_fit(j9, chain="covtl", formant="F2", delta_t_ms="+40", group="gp")
    assert len(x5) == f5["n"] == 5 and len(x9) == f9["n"] == 38, (len(x5), len(x9))
    assert abs(stats.linregress(x5, y5).slope - f5["slope"]) < 1e-9
    assert abs(stats.linregress(x9, y9).slope - f9["slope"]) < 1e-9

    fig, axes = plt.subplots(1, 2, figsize=(10.9, 5.0), dpi=200)
    specs = [("5 vowels", x5, y5, f5, "a"), ("9 vowels", x9, y9, f9, "b")]
    for ax, (title, x, y, f, tag) in zip(axes, specs):
        ax.set_title(title, fontsize=11)
        ax.set_xlim(1400, 2300)
        ax.set_ylim(500, 2250)
        xr = np.linspace(*ax.get_xlim(), 10)
        ax.plot(xr, xr, color="0.55", ls="--", lw=1.0, zorder=1)
        ax.scatter(x, y, s=42, marker="s", color="#c0392b",
                   edgecolor="black", linewidth=0.5, zorder=3)
        xfit = np.linspace(x.min() - 30, x.max() + 30, 50)
        ax.plot(xfit, f["slope"] * xfit + f["intercept"], color="#7b241c",
                lw=2.0, zorder=2)
        box = (f"n = {f['n']}, m = {f['slope']:.3f}, "
               f"b = {f['intercept']:.0f} Hz\nR\u00b2 = {f['R2']:.2f}")
        ax.text(0.035, 0.965, box, transform=ax.transAxes, va="top", ha="left",
                fontsize=9, bbox=dict(boxstyle="round,pad=0.45",
                                     fc="white", ec="0.45", lw=0.7))
        ax.grid(alpha=0.3, lw=0.5)
        ax.tick_params(labelsize=8)
        ax.text(0.995, 0.05, f"({tag})", transform=ax.transAxes, ha="right",
                fontsize=9, color="0.35")
    axes[0].set_ylabel("Consonantal F2 (Hz)", fontsize=9.5)
    axes[0].set_xlabel("Vowel target F2 (Hz)", fontsize=9.5)
    axes[1].set_xlabel("Vowel target F2 (Hz)", fontsize=9.5)
    fig.suptitle("Identifiability of the /g/ front half-line (gp), "
                 "COVTL chain, \u0394t = +40 ms", fontsize=12)
    fig.tight_layout(rect=(0.0, 0.0, 1.0, 0.94))
    fig.savefig(f"{OUTDIR}/fig3_gp_gain.png", dpi=200, facecolor="white")
    plt.close(fig)
    print("saved fig3_gp_gain.png")


fig2()
fig3()
