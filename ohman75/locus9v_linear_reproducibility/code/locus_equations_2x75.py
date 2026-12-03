#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Locus equations (LEs) of Öhman's 2×75 VCVs, plotted according to
Berthommier's prescriptions (Interspeech 2025, arXiv:2505.22455):
  - LEs: F2c (at fixed Δt from the closure center) regressed on F2v (stable vowel);
  - prescribed points: Δt = 0 ms (closure center) and Δt = 40 ms; the VC mirror
    (Δt = -40 ms, V1 side) is added (Öhman 1966 measured both sides);
  - split /g/ [gp] palatal (front vowels i,e) / [gv] velar (a,o,u),
    plus a pooled-/g/ fit as a stability control;
  - F2 and F3; two pipelines: covtl-pipeline (75) and vtl-pipeline (75).
F2 at the closure center is not measurable on the audio (silence / voicing bar
of the closure): estimated by linear interpolation between F2c1 (Δt=-40)
and F2c2 (Δt=+40). Double anti-artifact guard: F2v band on the measured side
±700 Hz AND corridor of the V1/V2 anchors ±450 Hz (±900/±600 Hz for F3).
Closure centers: covtl 0.535 s (fixed, validated by energy dip); vtl 0.2625 s
(.seg file: closure 75 ms after 50 ms silence + V1 175 ms).
"""
import json
import numpy as np
import pandas as pd
from scipy import stats
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from pathlib import Path
BASE = str(Path(__file__).resolve().parents[2])
LIBS = {
    "covtl": {"dir": f"{BASE}/ohman75_library", "tc": 0.535,
              "w_v1": (0.31, 0.43), "w_v2": (0.65, 0.80)},
    "vtl":   {"dir": f"{BASE}/vtl75_library", "tc": 0.2625,
              "w_v1": (0.10, 0.21), "w_v2": (0.35, 0.46)},
}
VOWELS = "aeiou"
FRONT = {"i", "e"}     # -> [gp] palatal ; a,o,u -> [gv] velar (prescription)
HALF_OCCL = 0.0375     # 75 ms (manifest) occlusion -> 37.5 ms half-window
GUARD = {"F2": (700.0, 450.0), "F3": (900.0, 600.0)}   # (side band, anchor corridor)


def median_win(df, col, t0, t1):
    w = df[(df.t_s >= t0) & (df.t_s <= t1)].dropna(subset=[col])
    return float(w[col].median()) if len(w) else np.nan


def guard(fc, f_anchor, f_v1, f_v2, formant):
    """Double anti-artifact guard: band on the measured side ± guard[0], corridor ± guard[1]."""
    if not np.isfinite(fc) or not np.isfinite(f_anchor):
        return np.nan, 1
    b_lo, b_hi = f_anchor - GUARD[formant][0], f_anchor + GUARD[formant][0]
    c_lo = min(f_v1, f_v2) - GUARD[formant][1]
    c_hi = max(f_v1, f_v2) + GUARD[formant][1]
    return (fc, 0) if (b_lo <= fc <= b_hi and c_lo <= fc <= c_hi) else (np.nan, 1)


def point_delta(df, col, tc, side, formant, fv1, fv2):
    """Frame closest to tc + side*0.040, outside the occlusion (12 ms tolerance)."""
    target = tc + side * 0.040
    bound = tc + side * (HALF_OCCL + 0.002)   # the frame must be out of the occlusion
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
    if np.ptp(x) < 1.0:      # identical Fv values -> degenerate regression
        return {"n": n, "slope": np.nan, "intercept": np.nan, "slope_se": np.nan,
                "R2": np.nan, "locus_hz": np.nan}
    lr = stats.linregress(x, y)
    f2l = lr.intercept / (1 - lr.slope) if abs(1 - lr.slope) > 1e-3 else np.nan
    f2l = f2l if np.isfinite(f2l) and 250 <= f2l <= 3500 else np.nan
    return {"n": n, "slope": lr.slope, "intercept": lr.intercept,
            "slope_se": lr.stderr, "R2": lr.rvalue ** 2, "locus_hz": f2l}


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
pts.to_csv(f"{BASE}/locus_equations_2x75_points.csv", index=False)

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
F.to_csv(f"{BASE}/locus_equations_2x75.csv", index=False)

# ------------------------------------------------------------------ figures
COL = {"b": "#1f77b4", "d": "#ff7f0e", "gp": "#2ca02c", "gv": "#d62728"}
MARK = {"b": "o", "d": "s", "gp": "^", "gv": "v"}
plt.rcParams.update({"font.family": "DejaVu Sans", "axes.unicode_minus": False})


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


# --- Figure 6 : F2 LEs, 2 pipelines x 3 prescribed points
fig, axes = plt.subplots(2, 3, figsize=(15.2, 9.4), sharex=True, sharey=True)
for i, lib in enumerate(LIBS):
    for j, dt in enumerate(("-40", "0", "+40")):
        ax = axes[i, j]
        for g in ("b", "d", "gp", "gv"):
            P = collect(points_rows, lib, "F2", dt).get(g, [])
            scatter_le(ax, P, g)
        ax.plot([500, 2600], [500, 2600], ls="--", lw=0.8, color="gray", zorder=1)
        ax.set_xlim(600, 2450); ax.set_ylim(400, 2600)
        title = {"-40": "Δt = −40 ms (V1 side, before closure)",
                 "0": "Δt = 0 ms (closure center, estimated)",
                 "+40": "Δt = +40 ms (V2 side, after release)"}[dt]
        ax.set_title(f"{lib}-pipeline — {title}", fontsize=10.5)
        if i == 1: ax.set_xlabel("Vowel F2v (Hz)", fontsize=10)
        if j == 0: ax.set_ylabel("Consonantal F2c (Hz)", fontsize=10)
        ax.legend(fontsize=6.8, loc="upper left", framealpha=0.9)
        ax.grid(alpha=0.25, lw=0.4)
fig.suptitle("F2v–F2c locus equations — Berthommier (Interspeech 2025) prescriptions: "
             "Δt = 0 and ±40 ms from the closure center, /g/ split [gp]/[gv]\n"
             "diamond = locus frequency F2L = b/(1−a); dashes = F2c = F2v diagonal",
             fontsize=12)
fig.tight_layout(rect=(0, 0, 1, 0.945))
fig.savefig(f"{BASE}/fig6_LE_F2_2x75.png", dpi=200); plt.close(fig)

# --- Figure 7 : S-shaped F2 trajectories + 5 key points
HIGHLIGHTS = ["a_b_i", "i_b_a", "a_d_i", "a_g_i", "o_b_u", "u_g_e"]
COLH = dict(zip(HIGHLIGHTS, ["#1f77b4", "#ff7f0e", "#2ca02c", "#d62728",
                             "#9467bd", "#8c564b"]))
fig, axes = plt.subplots(1, 2, figsize=(13.6, 5.8), sharey=True)
for i, lib in enumerate(LIBS):
    ax = axes[i]; cfg = LIBS[lib]; tc = cfg["tc"]
    for r in points_rows:
        if r["chain"] != lib:
            continue
        ts = [(t - tc) * 1000 for t, _ in r["traj"]]
        fs = [f for _, f in r["traj"]]
        hl = r["item"] in HIGHLIGHTS
        ax.plot(ts, fs, color=COLH.get(r["item"], "0.62"), lw=1.7 if hl else 0.5,
                alpha=0.95 if hl else 0.30, zorder=3 if hl else 1.5,
                label=r["item"] if hl else None)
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
    ax.set_title(f"{lib}-pipeline (75 trajectories)", fontsize=11)
    ax.set_xlabel("t − closure center (ms)", fontsize=10)
    if i == 0:
        ax.set_ylabel("F2 (Hz)", fontsize=10); ax.legend(fontsize=8, loc="upper left")
    ax.grid(alpha=0.25, lw=0.4)
fig.text(0.5, 0.005, "gray band = occlusion (75 ms); big dots = 5 key points "
          "(F2v1, F2c1, center, F2c2, F2v2); thin gray lines = 75 filtered trajectories",
          ha="center", fontsize=7.5, color="dimgray")
fig.suptitle("\"S-shaped\" F2 trajectories of the VCVs — 5 key points (Berthommier 2025): "
             "F2v1, F2c1(−40 ms), center, F2c2(+40 ms), F2v2", fontsize=12)
fig.tight_layout(rect=(0, 0.02, 1, 0.95))
fig.savefig(f"{BASE}/fig7_trajectoires_S_2x75.png", dpi=200); plt.close(fig)

# --- Figure 8 : F3 LEs at measurable points Δt = ±40
fig, axes = plt.subplots(2, 2, figsize=(11.8, 9.0), sharex=True, sharey=True)
for i, lib in enumerate(LIBS):
    for j, dt in enumerate(("-40", "+40")):
        ax = axes[i, j]
        for g in ("b", "d", "gp", "gv"):
            P = collect(points_rows, lib, "F3", dt).get(g, [])
            scatter_le(ax, P, g)
        ax.plot([1500, 3500], [1500, 3500], ls="--", lw=0.8, color="gray", zorder=1)
        ax.set_xlim(1750, 3200); ax.set_ylim(1500, 3400)
        ax.set_title(f"{lib}-pipeline — "
                     f"{'Δt = −40 ms (V1)' if dt == '-40' else 'Δt = +40 ms (V2)'}", fontsize=10.5)
        if i == 1: ax.set_xlabel("Vowel F3v (Hz)", fontsize=10)
        if j == 0: ax.set_ylabel("Consonantal F3c (Hz)", fontsize=10)
        ax.legend(fontsize=6.8, loc="upper left", framealpha=0.9)
        ax.grid(alpha=0.25, lw=0.4)
fig.suptitle("F3v–F3c locus equations at Δt = ±40 ms (the paper computes "
             "LEs for F2 and F3)", fontsize=12)
fig.tight_layout(rect=(0, 0, 1, 0.96))
fig.savefig(f"{BASE}/fig8_LE_F3_2x75.png", dpi=200); plt.close(fig)

# --- Figure 9 : locus frequency summary
fig, ax = plt.subplots(figsize=(9.8, 5.6))
xt = {"-40": 0, "0": 1, "+40": 2}
YLIM = (300, 2500)
k = 0
for _, f in F[(F.formant == "F2") & F.locus_hz.notna() & (~F.group.isin(["g_pool"]))].iterrows():
    if not (YLIM[0] <= f.locus_hz <= YLIM[1]):
        continue
    x = xt[f.delta_t_ms] + (0.0 if f.chain == "covtl" else 0.17)
    ax.scatter(x, f.locus_hz, s=56, marker=MARK[f.group], color=COL[f.group],
               alpha=0.95 if f.chain == "covtl" else 0.55,
               edgecolor="black" if f.chain == "covtl" else COL[f.group], linewidth=0.8,
               zorder=3)
    dy = 25 if k % 2 == 0 else -55      # vertical staggering of the labels
    ax.text(x + 0.06, f.locus_hz + dy, f"{f.locus_hz:.0f}", fontsize=6.5, ha="left")
    k += 1
ax.axhline(1700, ls="--", color="dimgray", lw=1.1)
ax.text(2.46, 1700, "alveolar locus\n≈ 1700 Hz (Öhman 1966)", fontsize=7.5,
        color="dimgray", va="center")
ax.set_xticks([0, 1, 2])
ax.set_xticklabels(["Δt = −40 ms\n(V1 side)", "Δt = 0 ms\n(center, estimated)",
                    "Δt = +40 ms\n(V2 side)"])
ax.set_xlim(-0.4, 3.0); ax.set_ylim(*YLIM)
ax.set_ylabel("Locus frequency F2L = b/(1−a) (Hz)")
ax.set_title("Locus frequencies F2L by stop, pipeline and prescribed point — "
             "solid: covtl, pale: vtl")
for g in COL:
    ax.scatter([], [], marker=MARK[g], color=COL[g], label=g)
ax.legend(fontsize=9, loc="upper right", title="group")
ax.grid(alpha=0.3, lw=0.4, axis="y")
fig.tight_layout()
fig.savefig(f"{BASE}/fig9_locus_F2L_2x75.png", dpi=200); plt.close(fig)

# ------------------------------------------------------------------ JSON summary
n_rejects = int(pts[[c for c in pts.columns if c.startswith("rej")]].sum().sum())
res = {
    "protocol": {
        "prescriptions": (
            "Berthommier (2025) Interspeech — F2v–F2c LEs at Δt = 0 ms "
            "(occlusion center) and Δt = 40 ms; VC mirror at Δt = −40 ms "
            "added; /g/ split [gp] front (i,e) / [gv] back (a,o,u); LEs "
            "computed for F2 and F3."),
        "measurement": "LPC 16 kHz, 25 ms window, 10 ms step — formant CSVs from both libraries",
        "points": ("F2v1/F2v2: median over stable windows; F2c1/F2c2: frame closest "
                   "to Δt = ±40 ms outside the occlusion (12 ms tolerance); F2 center: "
                   "linear interpolation between F2c1 and F2c2 (inaudible closure)"),
        "guard": ("double anti-artifact guard: band on the measured side (F2v±700 Hz; "
                  "F3v±900 Hz) and corridor of the V1/V2 anchors (±450 Hz; F3 ±600 Hz)"),
        "occlusion_centers_s": {"covtl": 0.535, "vtl": 0.2625},
        "occlusion_ms": 75,
        "guard_rejections": n_rejects,
    },
    "fits": fits,
}
with open(f"{BASE}/locus_equations_2x75.json", "w", encoding="utf-8") as fh:
    json.dump(res, fh, ensure_ascii=False, indent=1, allow_nan=True)

pd.set_option("display.width", 200)
print(pts[["F2v1", "F2c1", "F2center", "F2c2", "F2v2"]].describe().round(0).to_string())
print("\n--- F2 LEs ---")
print(F[F.formant == "F2"].round(3).to_string(index=False))
print("\n--- F3 LEs (summary) ---")
print(F[F.formant == "F3"][["chain", "delta_t_ms", "group", "n", "slope", "R2",
                            "locus_hz"]].round(3).to_string(index=False))
print("\nguard rejects:", n_rejects)
print("figures: fig6_LE_F2_2x75.png, fig7_trajectoires_S_2x75.png, "
      "fig8_LE_F3_2x75.png, fig9_locus_F2L_2x75.png")
