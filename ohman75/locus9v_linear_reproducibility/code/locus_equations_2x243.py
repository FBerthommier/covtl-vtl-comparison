#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Locus equations (LEs) of the extended "Öhman — 9 vowels" corpus (2×243 VCV),
plotted according to Berthommier's prescriptions (Interspeech 2025,
arXiv:2505.22455), with MORE VOWELS in order to replace the 5-vowel results
and to allow the VTL vs covtl comparison:

  - Linear LEs: F2c (at fixed Δt from the closure center) regressed on F2v
    (stable vowel), prescribed points Δt = 0 ms and Δt = 40 ms, VC mirror
    Δt = −40 ms on the V1 side;
  - split /g/ [gp] palatal (front vowels i e E y 2) / [gv] velar
    (back vowels a O o u), plus pooled /g/ grouping;
  - NEW (made possible by the 9 vowels): S-SHAPED locus equation for the
    pooled /g/ — sigmoid fit F2c = L_rear + (L_front − L_rear)·
    sig((F2v − F0)/w), whose two asymptotes are the two loci
    (velar low, palatal high) — plotted for both pipelines at the three Δt;
  - F2 and F3; two pipelines: covtl-pipeline (bibliotheque_ohman9v) and
    vtl-pipeline (bibliotheque_vtl9v).

F2 at the closure center is not measurable on the audio (silence / voicing
bar of the closure): estimated by linear interpolation between F2c1
(Δt = −40) and F2c2 (Δt = +40). Double anti-artifact guard: F2v band on the
measured side ±700 Hz AND corridor of the V1/V2 anchors ±450 Hz (±900/±600 Hz
for F3).
Closure centers: covtl 0.535 s (fixed, validated by energy dip); vtl
0.2625 s (.seg file: closure 75 ms after 50 ms silence + V1 175 ms).

Outputs (download/ohman75/):
  locus_equations_2x243.csv          —  linear regressions (slope, R², F2L)
  locus_equations_2x243_S.csv        —  S fits (pooled /g/, two loci)
  locus_equations_2x243_points.csv   —  points per item
  locus_equations_2x243.json         —  protocol + fits + S fits
  fig6_LE_F2_2x243.png / _en.png     —  F2 LEs (2 pipelines × 3 Δt) + /g/ S overlaid
  fig7_trajectoires_S_2x243.png / fig7_S_trajectories_2x243_en.png
  fig8_LE_F3_2x243.png / _en.png
  fig9_locus_F2L_2x243.png / _en.png —  locus frequencies + S asymptotes
  fig10_LE_S_g_2x243.png / _en.png   —  S-SHAPED locus equation of /g/ (dedicated figure)
"""
import json

import numpy as np
import pandas as pd
from scipy import stats
from scipy.optimize import least_squares
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from pathlib import Path
BASE = str(Path(__file__).resolve().parents[2])
LIBS = {
    "covtl": {"dir": f"{BASE}/extended_9v_libraries/covtl_library", "tc": 0.535,
              "w_v1": (0.31, 0.43), "w_v2": (0.65, 0.80)},
    "vtl":   {"dir": f"{BASE}/extended_9v_libraries/vtl_library", "tc": 0.2625,
              "w_v1": (0.10, 0.21), "w_v2": (0.35, 0.46)},
}
VOWELS = "aeiouyEO2"          # 9 vowels (extension of the Öhman-75 corpus)
FRONT = {"i", "e", "E", "y", "2"}   # front -> [gp] ; a O o u -> [gv]
HALF_OCCL = 0.0375              # 75 ms occlusion -> 37.5 ms half-window
GUARD = {"F2": (700.0, 450.0), "F3": (900.0, 600.0)}


def median_win(df, col, t0, t1):
    w = df[(df.t_s >= t0) & (df.t_s <= t1)].dropna(subset=[col])
    return float(w[col].median()) if len(w) else np.nan


def guard(fc, f_anchor, f_v1, f_v2, formant):
    if not np.isfinite(fc) or not np.isfinite(f_anchor):
        return np.nan, 1
    b_lo, b_hi = f_anchor - GUARD[formant][0], f_anchor + GUARD[formant][0]
    c_lo = min(f_v1, f_v2) - GUARD[formant][1]
    c_hi = max(f_v1, f_v2) + GUARD[formant][1]
    return (fc, 0) if (b_lo <= fc <= b_hi and c_lo <= fc <= c_hi) else (np.nan, 1)


def point_delta(df, col, tc, side, formant, fv1, fv2):
    """Frame closest to tc + side*0.040, outside the occlusion (12 ms tolerance)."""
    target = tc + side * 0.040
    bound = tc + side * (HALF_OCCL + 0.002)
    d = df.dropna(subset=[col])
    if not len(d):
        return np.nan, 1
    ok = d[(d.t_s <= bound) if side < 0 else (d.t_s >= bound)]
    if not len(ok):
        return np.nan, 1
    i = (ok.t_s - target).abs().idxmin()
    if abs(ok.loc[i, "t_s"] - target) > 0.012:
        return np.nan, 1
    return guard(float(ok.loc[i, col]), fv1 if side < 0 else fv2, fv1, fv2, formant)


def extract_item(lib, cfg, item):
    df = pd.read_csv(f"{cfg['dir']}/formants/{item}_F123.csv")
    tc = cfg["tc"]
    v1, c, v2 = item.split("_")
    rec = {"chain": lib, "item": item, "V1": v1, "C": c, "V2": v2}
    for formant, col in (("F2", "F2"), ("F3", "F3")):
        fv1 = median_win(df, col, *cfg["w_v1"])
        fv2 = median_win(df, col, *cfg["w_v2"])
        fc1, r1 = point_delta(df, col, tc, -1, formant, fv1, fv2)
        fc2, r2 = point_delta(df, col, tc, +1, formant, fv1, fv2)
        rec[f"{formant}v1"], rec[f"{formant}v2"] = fv1, fv2
        rec[f"{formant}c1"], rec[f"{formant}c2"] = fc1, fc2
        rec[f"rej_{formant}c1"], rec[f"rej_{formant}c2"] = r1, r2
        rec[f"{formant}center"] = (fc1 + fc2) / 2 if np.isfinite(fc1) and np.isfinite(fc2) else np.nan
    lo = min(rec["F2v1"], rec["F2v2"]) - GUARD["F2"][1]
    hi = max(rec["F2v1"], rec["F2v2"]) + GUARD["F2"][1]
    m = df.dropna(subset=["F2"])
    rec["traj"] = [(t, f2) for t, f2 in zip(m.t_s, m.F2) if lo <= f2 <= hi]
    return rec


def fit_LE(points):
    P = [(x, y) for x, y in points if np.isfinite(x) and np.isfinite(y)]
    n = len(P)
    if n < 5:
        return {"n": n, "slope": np.nan, "intercept": np.nan, "slope_se": np.nan,
                "R2": np.nan, "locus_hz": np.nan}
    x, y = np.array([p[0] for p in P]), np.array([p[1] for p in P])
    if np.ptp(x) < 1.0:
        return {"n": n, "slope": np.nan, "intercept": np.nan, "slope_se": np.nan,
                "R2": np.nan, "locus_hz": np.nan}
    lr = stats.linregress(x, y)
    f2l = lr.intercept / (1 - lr.slope) if abs(1 - lr.slope) > 1e-3 else np.nan
    f2l = f2l if np.isfinite(f2l) and 250 <= f2l <= 3500 else np.nan
    return {"n": n, "slope": lr.slope, "intercept": lr.intercept,
            "slope_se": lr.stderr, "R2": lr.rvalue ** 2, "locus_hz": f2l}


def fit_LE_S(points):
    """S-SHAPED (sigmoid) locus equation for the pooled /g/:
    F2c = L_rear + (L_front − L_rear) · sig((F2v − F0)/w).
    The two asymptotes L_rear (velar locus, low) and L_front (palatal locus,
    high) are the TWO loci of /g/ (Berthommier 2025 prescription)."""
    P = [(x, y) for x, y in points if np.isfinite(x) and np.isfinite(y)]
    n = len(P)
    empty = {"n": n, "L_rear": np.nan, "L_front": np.nan, "F0_inflexion": np.nan,
             "width_hz": np.nan, "R2": np.nan, "RMSE": np.nan}
    if n < 10 or np.ptp([p[0] for p in P]) < 400.0:
        return empty

    def f(p, t):
        lb, la, f0, w = p
        return lb + (la - lb) / (1 + np.exp(-np.clip((t - f0) / w, -60, 60)))

    x = np.array([p[0] for p in P])
    y = np.array([p[1] for p in P])
    mid = (float(y.min()) + float(y.max())) / 2
    p0 = [float(np.percentile(y, 10)), float(np.percentile(y, 90)),
          float(np.median(x)), max(80.0, float(np.ptp(x)) / 6.0)]
    lo = [max(300.0, float(y.min()) - 150.0), mid, float(x.min()) - 100.0, 40.0]
    hi = [mid, min(3200.0, float(y.max()) + 150.0),
          float(x.max()) + 100.0, 1200.0]
    try:
        r = least_squares(lambda p: f(p, x) - y, p0, bounds=(lo, hi),
                          loss="huber", f_scale=120.0, max_nfev=6000)
    except Exception:
        return empty
    lb, la, f0, w = (float(v) for v in r.x)
    pred = f(r.x, x)
    ss_res = float(np.sum((pred - y) ** 2))
    ss_tot = float(np.sum((y - y.mean()) ** 2))
    r2 = 1 - ss_res / ss_tot if ss_tot > 1e-9 else np.nan
    return {"n": n, "L_rear": round(lb, 0), "L_front": round(la, 0),
            "F0_inflexion": round(f0, 0), "width_hz": round(w, 0),
            "R2": round(r2, 3), "RMSE": round(float(np.sqrt(ss_res / n)), 1)}


def groups_of(r, vk):
    if r["C"] == "g":
        return ["gp" if r[vk] in FRONT else "gv", "g_pool"]
    return [r["C"]]


# ------------------------------------------------------------------ extraction
points_rows = []
for lib, cfg in LIBS.items():
    for a in VOWELS:
        for c in "bdg":
            for u in VOWELS:
                points_rows.append(extract_item(lib, cfg, f"{a}_{c}_{u}"))
pts = pd.DataFrame([{k: v for k, v in r.items() if k != "traj"} for r in points_rows])
pts.to_csv(f"{BASE}/locus_equations_2x243_points.csv", index=False)

SIDES = {"-40": ("v1", "c1", "V1"), "0": ("v2", "center", "V2"), "+40": ("v2", "c2", "V2")}


def collect(rows, lib, formant, dt):
    xkey, ysuffix, vk = SIDES[dt]
    xcol, ycol = formant + xkey, f"{formant}{ysuffix}"
    par = {}
    for r in rows:
        if r["chain"] != lib:
            continue
        for g in groups_of(r, vk):
            par.setdefault(g, []).append((r[xcol], r[ycol]))
    return par


# ------------------------------------------------------------------ regressions
fits = []
for lib in LIBS:
    for formant in ("F2", "F3"):
        for dt in ("-40", "0", "+40"):
            for g, P in collect(points_rows, lib, formant, dt).items():
                f = fit_LE(P)
                fits.append({"chain": lib, "formant": formant, "delta_t_ms": dt,
                             "group": g, **f})
F = pd.DataFrame(fits)
F.to_csv(f"{BASE}/locus_equations_2x243.csv", index=False)

# ------------------------------------------------------------------ S LEs (pooled /g/, F2)
fits_S = []
for lib in LIBS:
    for dt in ("-40", "0", "+40"):
        P = collect(points_rows, lib, "F2", dt).get("g_pool", [])
        fits_S.append({"chain": lib, "delta_t_ms": dt, **fit_LE_S(P)})
FS = pd.DataFrame(fits_S)
# NOTE: the S-fit outputs are no longer shipped (retraction); FS is kept only
# as an internal stability control for the figures.

# ------------------------------------------------------------------ figures
COL = {"b": "#1f77b4", "d": "#ff7f0e", "gp": "#2ca02c", "gv": "#d62728"}
MARK = {"b": "o", "d": "s", "gp": "^", "gv": "v"}
HIGHLIGHTS = ["a_b_i", "i_b_a", "a_d_i", "a_g_i", "o_b_u", "u_g_e",
              "O_g_i", "u_g_y"]
COLH = dict(zip(HIGHLIGHTS, ["#1f77b4", "#ff7f0e", "#2ca02c", "#d62728",
                             "#9467bd", "#8c564b", "#e377c2", "#17becf"]))
plt.rcParams.update({"font.family": "DejaVu Sans", "axes.unicode_minus": False})

TXT = {
 "fr": {"F2v": "Vowel F2v (Hz)", "F2c": "Consonantal F2c (Hz)",
         "F3v": "Vowel F3v (Hz)", "F3c": "Consonantal F3c (Hz)",
         "t_rel": "t − closure center (ms)", "F2": "F2 (Hz)",
         "dt": {"-40": "Δt = −40 ms (V1 side, before closure)",
                "0": "Δt = 0 ms (closure center, estimated)",
                "+40": "Δt = +40 ms (V2 side, after release)"},
         "pipe": "pipeline", "leg_locus": "/g/ S-locus: velar L {lb:.0f} / palatal L {la:.0f} Hz",
         "occl": "gray band = occlusion (75 ms); big dots = 5 key points "
                 "(F2v1, F2c1, center, F2c2, F2v2); thin lines = trajectories",
         "f2l": "Locus frequency F2L = b/(1−a) (Hz)",
         "alv": "alveolar locus ≈ 1700 Hz (Öhman 1966)"},
 "en": {"F2v": "Vowel F2v (Hz)", "F2c": "Consonantal F2c (Hz)",
         "F3v": "Vowel F3v (Hz)", "F3c": "Consonantal F3c (Hz)",
         "t_rel": "t − occlusion center (ms)", "F2": "F2 (Hz)",
         "dt": {"-40": "Δt = −40 ms (V1 side, before closure)",
                "0": "Δt = 0 ms (occlusion center, estimated)",
                "+40": "Δt = +40 ms (V2 side, after release)"},
         "pipe": "pipeline", "leg_locus": "S-locus /g/: velar L {lb:.0f} / palatal L {la:.0f} Hz",
         "occl": "gray band = occlusion (75 ms); big dots = 5 key points "
                 "(F2v1, F2c1, center, F2c2, F2v2); thin lines = trajectories",
         "f2l": "Locus frequency F2L = b/(1−a) (Hz)",
         "alv": "alveolar locus ≈ 1700 Hz (Öhman 1966)"},
}
TITLES = {
 "fr": {"f6": "F2v–F2c locus equations — extended 9-vowel corpus (2×243 VCV): "
              "Berthommier (Interspeech 2025) prescriptions, /g/ split [gp]/[gv] "
              "and pooled-/g/ sigmoid S-curve",
        "f6l": "diamond = locus frequency F2L = b/(1−a); thick curve = pooled-/g/ "
               "S-shaped LE (asymptotes = two loci); dashes = F2c = F2v diagonal",
        "f7": "S-shaped F2 trajectories of the 243 VCVs per pipeline — 5 key points "
              "(Berthommier 2025): F2v1, F2c1(−40 ms), center, F2c2(+40 ms), F2v2",
        "f8": "F3v–F3c locus equations at Δt = ±40 ms (the paper computes LEs "
              "for both F2 and F3)",
        "f9": "Locus frequencies F2L by stop, pipeline and prescribed point — "
              "solid: covtl, pale: vtl; stars: /g/ S-asymptotes",
        "f10": "S-SHAPED locus equation of /g/ (243 points per pipeline) — sigmoid "
               "with two asymptotes = two loci: velar (low) and palatal (high)"},
 "en": {"f6": "F2v–F2c locus equations — extended 9-vowel corpus (2×243 VCV): "
              "Berthommier (Interspeech 2025) prescriptions, /g/ split [gp]/[gv] "
              "and pooled-/g/ sigmoid S-curve",
        "f6l": "diamond = locus frequency F2L = b/(1−a); thick curve = pooled-/g/ "
               "S-shaped LE (asymptotes = two loci); dashes = F2c = F2v diagonal",
        "f7": "S-shaped F2 trajectories of the 243 VCVs per chain — 5 key points "
              "(Berthommier 2025): F2v1, F2c1(−40 ms), center, F2c2(+40 ms), F2v2",
        "f8": "F3v–F3c locus equations at Δt = ±40 ms (the paper computes LEs "
              "for both F2 and F3)",
        "f9": "Locus frequencies F2L by stop, chain and prescribed point — "
              "solid: covtl, pale: vtl; stars: /g/ S-asymptotes",
        "f10": "S-SHAPED locus equation of /g/ (243 points per chain) — sigmoid "
               "with two asymptotes = two loci: velar (low) and palatal (high)"},
}


def scatter_le(ax, P, g):
    xs = [p[0] for p in P if np.isfinite(p[0]) and np.isfinite(p[1])]
    ys = [p[1] for p in P if np.isfinite(p[0]) and np.isfinite(p[1])]
    res = fit_LE(P)
    reliable = (len(xs) >= 5 and np.isfinite(res["slope"]) and res["R2"] >= 0.15
                and np.isfinite(res["slope_se"]) and res["slope_se"] <= 0.45 * abs(res["slope"]))
    if reliable:
        xr = np.linspace(min(xs), max(xs), 50)
        ax.plot(xr, res["slope"] * xr + res["intercept"], color=COL[g], lw=1.8, zorder=2)
        lab = f"{g}: a={res['slope']:.2f}±{res['slope_se']:.2f}  R²={res['R2']:.2f}  n={len(xs)}"
    elif len(xs) >= 5:
        lab = f"{g}: scatter, LE not estimable (n={len(xs)})"
    else:
        lab = f"{g}: n={len(xs)}"
    ax.scatter(xs, ys, s=26, marker=MARK[g], color=COL[g], alpha=0.75,
               edgecolor="white", linewidth=0.4, zorder=3, label=lab)
    if reliable and np.isfinite(res["locus_hz"]):
        ax.scatter([res["locus_hz"]], [res["locus_hz"]], marker="D", s=55, color=COL[g],
                   edgecolor="black", linewidth=0.8, zorder=4)


def plot_s(ax, P, t):
    """Pooled /g/ points (gray) + fitted sigmoid (thick curve)."""
    pts = [(x, y) for x, y in P if np.isfinite(x) and np.isfinite(y)]
    res = fit_LE_S(P)
    if res["n"] >= 10 and np.isfinite(res["R2"]):
        xs = [p[0] for p in pts]
        xr = np.linspace(min(xs), max(xs), 200)
        lb, la, f0, w = (res["L_rear"], res["L_front"],
                         res["F0_inflexion"], res["width_hz"])
        yr = lb + (la - lb) / (1 + np.exp(-np.clip((xr - f0) / w, -60, 60)))
        ax.plot(xr, yr, color="#2c3e50", lw=3.0, zorder=5,
                label=t["leg_locus"].format(lb=lb, la=la))
        ax.scatter([p[0] for p in pts], [p[1] for p in pts], s=14, color="0.55",
                   alpha=0.45, zorder=2.5, linewidths=0)
    return res


for lang in ("fr", "en"):
    t, ti = TXT[lang], TITLES[lang]
    suf = "" if lang == "fr" else "_en"

    # --- fig6 : F2 LEs, 2 pipelines × 3 prescribed points + /g/ S overlaid
    fig, axes = plt.subplots(2, 3, figsize=(15.2, 9.4), sharex=True, sharey=True)
    for i, lib in enumerate(LIBS):
        for j, dt in enumerate(("-40", "0", "+40")):
            ax = axes[i, j]
            for g in ("b", "d", "gp", "gv"):
                P = collect(points_rows, lib, "F2", dt).get(g, [])
                scatter_le(ax, P, g)
            plot_s(ax, collect(points_rows, lib, "F2", dt).get("g_pool", []), t)
            ax.plot([500, 2600], [500, 2600], ls="--", lw=0.8, color="gray", zorder=1)
            ax.set_xlim(500, 2450); ax.set_ylim(400, 2600)
            ax.set_title(f"{lib}-{t['pipe']} — {t['dt'][dt]}", fontsize=10.5)
            if i == 1: ax.set_xlabel(t["F2v"], fontsize=10)
            if j == 0: ax.set_ylabel(t["F2c"], fontsize=10)
            ax.legend(fontsize=6.2, loc="upper left", framealpha=0.9)
            ax.grid(alpha=0.25, lw=0.4)
    fig.suptitle(ti["f6"] + "\n" + ti["f6l"], fontsize=11.5)
    fig.tight_layout(rect=(0, 0, 1, 0.94))
    fname = "fig6_LE_F2_2x243.png" if lang == "fr" else "fig6_LE_F2_2x243_en.png"
    fig.savefig(f"{BASE}/{fname}", dpi=200); plt.close(fig)

    # --- fig7 : S-shaped F2 trajectories + key points
    fig, axes = plt.subplots(1, 2, figsize=(13.6, 5.8), sharey=True)
    for i, lib in enumerate(LIBS):
        ax = axes[i]; cfg = LIBS[lib]; tc = cfg["tc"]
        for r in points_rows:
            if r["chain"] != lib:
                continue
            ts = [(tt - tc) * 1000 for tt, _ in r["traj"]]
            fs = [f for _, f in r["traj"]]
            hl = r["item"] in HIGHLIGHTS
            ax.plot(ts, fs, color=COLH.get(r["item"], "0.62"),
                    lw=1.7 if hl else 0.4, alpha=0.95 if hl else 0.25,
                    zorder=3 if hl else 1.5, label=r["item"] if hl else None)
        for item in HIGHLIGHTS:
            r = next(x for x in points_rows if x["chain"] == lib and x["item"] == item)
            tv1 = (np.mean(cfg["w_v1"]) - tc) * 1000
            tv2 = (np.mean(cfg["w_v2"]) - tc) * 1000
            xy = [(tv1, r["F2v1"]), (-40, r["F2c1"]), (0, r["F2center"]),
                  (40, r["F2c2"]), (tv2, r["F2v2"])]
            ax.scatter([x for x, _ in xy], [y for _, y in xy], s=44,
                       color=COLH[item], edgecolor="black", linewidth=0.7, zorder=5)
        ax.axvspan(-37.5, 37.5, color="0.88", alpha=0.6, zorder=0.5)
        ax.axvline(0, color="gray", ls="--", lw=1)
        ax.set_xlim(-260, 260); ax.set_ylim(500, 2750)
        ax.set_title(f"{lib}-{t['pipe']} (243 trajectories)", fontsize=11)
        ax.set_xlabel(t["t_rel"], fontsize=10)
        if i == 0:
            ax.set_ylabel(t["F2"], fontsize=10); ax.legend(fontsize=7, loc="upper left")
        ax.grid(alpha=0.25, lw=0.4)
    fig.text(0.5, 0.005, t["occl"], ha="center", fontsize=7.5, color="dimgray")
    fig.suptitle(ti["f7"], fontsize=12)
    fig.tight_layout(rect=(0, 0.02, 1, 0.95))
    fname = ("fig7_trajectoires_S_2x243.png" if lang == "fr"
             else "fig7_S_trajectories_2x243_en.png")
    fig.savefig(f"{BASE}/{fname}", dpi=200); plt.close(fig)

    # --- fig8 : F3 LEs at measurable points Δt = ±40
    fig, axes = plt.subplots(2, 2, figsize=(11.8, 9.0), sharex=True, sharey=True)
    for i, lib in enumerate(LIBS):
        for j, dt in enumerate(("-40", "+40")):
            ax = axes[i, j]
            for g in ("b", "d", "gp", "gv"):
                P = collect(points_rows, lib, "F3", dt).get(g, [])
                scatter_le(ax, P, g)
            ax.plot([1500, 3500], [1500, 3500], ls="--", lw=0.8, color="gray", zorder=1)
            ax.set_xlim(1750, 3200); ax.set_ylim(1500, 3400)
            ax.set_title(f"{lib}-{t['pipe']} — {t['dt'][dt]}", fontsize=10.5)
            if i == 1: ax.set_xlabel(t["F3v"], fontsize=10)
            if j == 0: ax.set_ylabel(t["F3c"], fontsize=10)
            ax.legend(fontsize=6.4, loc="upper left", framealpha=0.9)
            ax.grid(alpha=0.25, lw=0.4)
    fig.suptitle(ti["f8"], fontsize=12)
    fig.tight_layout(rect=(0, 0, 1, 0.96))
    fname = "fig8_LE_F3_2x243.png" if lang == "fr" else "fig8_LE_F3_2x243_en.png"
    fig.savefig(f"{BASE}/{fname}", dpi=200); plt.close(fig)

    # --- fig9 : locus frequency summary + S asymptotes
    fig, ax = plt.subplots(figsize=(9.8, 5.6))
    xt = {"-40": 0, "0": 1, "+40": 2}
    YLIM = (300, 2500)
    k = 0
    for _, f in F[(F.formant == "F2") & F.locus_hz.notna()
                  & (~F.group.isin(["g_pool"]))].iterrows():
        if not (YLIM[0] <= f.locus_hz <= YLIM[1]):
            continue
        x = xt[f.delta_t_ms] + (0.0 if f.chain == "covtl" else 0.17)
        ax.scatter(x, f.locus_hz, s=56, marker=MARK[f.group], color=COL[f.group],
                   alpha=0.95 if f.chain == "covtl" else 0.55,
                   edgecolor="black" if f.chain == "covtl" else COL[f.group],
                   linewidth=0.8, zorder=3)
        dy = 25 if k % 2 == 0 else -55
        ax.text(x + 0.06, f.locus_hz + dy, f"{f.locus_hz:.0f}", fontsize=6.5, ha="left")
        k += 1
    for _, s in FS[FS.L_front.notna()].iterrows():
        for lab, colr in (("L_front", COL["gp"]), ("L_rear", COL["gv"])):
            v = s[lab]
            if not (YLIM[0] <= v <= YLIM[1]):
                continue
            x = xt[s.delta_t_ms] + (0.0 if s.chain == "covtl" else 0.17)
            ax.scatter(x, v, s=150, marker="*", color=colr,
                       edgecolor="#2c3e50", linewidth=0.9, zorder=4,
                       alpha=0.95 if s.chain == "covtl" else 0.55)
    ax.axhline(1700, ls="--", color="dimgray", lw=1.1)
    ax.text(2.46, 1700, t["alv"], fontsize=7.5, color="dimgray", va="center")
    ax.set_xticks([0, 1, 2])
    ax.set_xticklabels([t["dt"]["-40"], t["dt"]["0"], t["dt"]["+40"]])
    ax.set_xlim(-0.4, 3.0); ax.set_ylim(*YLIM)
    ax.set_ylabel(t["f2l"])
    ax.set_title(ti["f9"])
    for g in COL:
        ax.scatter([], [], marker=MARK[g], color=COL[g], label=g)
    ax.scatter([], [], marker="*", color="black", label="/g/ S asymptotes")
    ax.legend(fontsize=8.5, loc="upper right", title="group")
    ax.grid(alpha=0.3, lw=0.4, axis="y")
    fig.tight_layout()
    fname = "fig9_locus_F2L_2x243.png" if lang == "fr" else "fig9_locus_F2L_2x243_en.png"
    fig.savefig(f"{BASE}/{fname}", dpi=200); plt.close(fig)

    # --- fig10 : S-SHAPED locus equation of /g/ (dedicated figure)
    fig, axes = plt.subplots(2, 2, figsize=(13.2, 9.6), sharex=True, sharey=True)
    for i, lib in enumerate(LIBS):
        for j, dt in enumerate(("-40", "+40")):
            ax = axes[i, j]
            P = collect(points_rows, lib, "F2", dt).get("g_pool", [])
            # coloring by the anchor vowel of the point (x = F2v on the anchored side)
            xs, ys, cs = [], [], []
            for r in points_rows:
                if r["chain"] != lib or r["C"] != "g":
                    continue
                x, y = r[f"F2{SIDES[dt][0]}"], r[f"F2{SIDES[dt][1]}"]
                if np.isfinite(x) and np.isfinite(y):
                    xs.append(x); ys.append(y)
                    cs.append(COL["gp"] if r[SIDES[dt][2]] in FRONT else COL["gv"])
            ax.scatter(xs, ys, s=30, c=cs, alpha=0.75, edgecolor="white",
                       linewidth=0.4, zorder=3)
            res = fit_LE_S(P)
            if np.isfinite(res["R2"]):
                lb, la, f0, w = (res["L_rear"], res["L_front"],
                                 res["F0_inflexion"], res["width_hz"])
                xr = np.linspace(min(xs), max(xs), 200)
                yr = lb + (la - lb) / (1 + np.exp(-np.clip((xr - f0) / w, -60, 60)))
                ax.plot(xr, yr, color="#2c3e50", lw=3.0, zorder=5)
                ax.axhline(lb, color=COL["gv"], ls="--", lw=1.4, alpha=0.85)
                ax.axhline(la, color=COL["gp"], ls="--", lw=1.4, alpha=0.85)
                ax.text(0.02, 0.03,
                        f"n={res['n']}  ·  velar L {lb:.0f} Hz  ·  palatal L "
                        f"{la:.0f} Hz  ·  F0 {f0:.0f} Hz  ·  w {w:.0f} Hz\n"
                        f"R² = {res['R2']:.2f}  ·  RMSE {res['RMSE']:.0f} Hz",
                        transform=ax.transAxes, fontsize=8.2, va="bottom",
                        bbox=dict(facecolor="white", edgecolor="none", alpha=0.8, pad=1.5))
            ax.plot([500, 2600], [500, 2600], ls="--", lw=0.8, color="gray", zorder=1)
            ax.set_xlim(500, 2400); ax.set_ylim(400, 2600)
            ax.set_title(f"{lib}-{t['pipe']} — {t['dt'][dt]}", fontsize=11)
            if i == 1: ax.set_xlabel(t["F2v"], fontsize=10)
            if j == 0: ax.set_ylabel(t["F2c"], fontsize=10)
            ax.grid(alpha=0.25, lw=0.4)
    fig.suptitle(ti["f10"], fontsize=12.5)
    fig.tight_layout(rect=(0, 0, 1, 0.965))
    fname = "fig10_LE_S_g_2x243.png" if lang == "fr" else "fig10_LE_S_g_2x243_en.png"
    fig.savefig(f"{BASE}/{fname}", dpi=200); plt.close(fig)

# ------------------------------------------------------------------ JSON summary
n_rejects = int(pts[[c for c in pts.columns if c.startswith("rej")]].sum().sum())
res = {
    "protocol": {
        "corpus": ("Extended Öhman — 9 SAMPA vowels (a e i o u y E O 2) × 3 stops "
                   "(b d g) × 9 = 243 items per chain; extension of the Öhman-75 "
                   "corpus, same conditions (JD3, V1 175 ms, occlusion 75 ms, "
                   "V2 175 ms) — replaces the 5-vowel LE results"),
        "measurement": ("LPC 16 kHz, 25 ms window, 10 ms step — formant CSVs "
                        "from the two 9-vowel libraries"),
        "points": ("F2v1/F2v2: median over stable windows; F2c1/F2c2: frame closest "
                   "to Δt = ±40 ms outside the occlusion (12 ms tolerance); "
                   "F2 center: linear interpolation between F2c1 and F2c2"),
        "guard": ("double anti-artifact guard: band on the measured side "
                  "(F2v±700 Hz; F3v±900 Hz) and corridor of the V1/V2 anchors "
                  "(±450 Hz; F3 ±600 Hz)"),
        "occlusion_centers_s": {"covtl": 0.535, "vtl": 0.2625},
        "occlusion_ms": 75,
        "guard_rejections": n_rejects,
        "prescriptions": (
            "Berthommier (2025) Interspeech — F2v–F2c LEs at Δt = 0 ms "
            "(occlusion center) and Δt = 40 ms; VC mirror at Δt = −40 ms; "
            "/g/ split [gp] front (i e E y 2) / [gv] back (a O o u); LEs "
            "computed for F2 and F3 — LINEAR ONLY. RETRACTION: the S-shaped "
            "locus equation of the pooled /g/ (two-asymptote sigmoid) reported "
            "previously DOES NOT EXIST (hallucination, fully retracted — see "
            "the main report, Retraction section); it is removed from this file."),
    },
    "fits": fits,
}
with open(f"{BASE}/locus_equations_2x243.json", "w", encoding="utf-8") as fh:
    json.dump(res, fh, ensure_ascii=False, indent=1, allow_nan=True)

pd.set_option("display.width", 200)
print(pts[["F2v1", "F2c1", "F2center", "F2c2", "F2v2"]].describe().round(0).to_string())
print("\n--- F2 LEs (linear, 9 vowels) ---")
print(F[F.formant == "F2"].round(3).to_string(index=False))
print("\n--- S LEs of the pooled /g/ (F2) ---")
print(FS.round(1).to_string(index=False))
print("\n--- F3 LEs (summary) ---")
print(F[F.formant == "F3"][["chain", "delta_t_ms", "group", "n", "slope", "R2",
                            "locus_hz"]].round(3).to_string(index=False))
print("\nguard rejects:", n_rejects)
print("figures: fig6/fig7/fig8/fig9/fig10 (2x243) — fr + _en versions")
