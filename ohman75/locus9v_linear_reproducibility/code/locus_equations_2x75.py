#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Équations du locus (LE) des 2×75 VCV d'Öhman, tracées selon les prescriptions
de Berthommier (Interspeech 2025, arXiv:2505.22455) :
  - LE : F2c (à Δt fixé du centre d'occlusion) régressé sur F2v (voyelle stable) ;
  - points prescrits : Δt = 0 ms (centre d'occlusion) et Δt = 40 ms ; le miroir VC
    (Δt = -40 ms, côté V1) est ajouté (Öhman 1966 mesurait les deux côtés) ;
  - /g/ ventilé [gp] palatale (voyelles antérieures i,e) / [gv] vélaire (a,o,u),
    plus un ajustement /g/ regroupé pour contrôle de stabilité ;
  - F2 et F3 ; deux chaînes : covtl-pipeline (75) et vtl-pipeline (75).
Le F2 au centre d'occlusion n'est pas mesurable sur l'audio (silence / barre de
voisement de fermeture) : estimation par interpolation linéaire entre F2c1 (Δt=-40)
et F2c2 (Δt=+40). Garde anti-artefacts double : bande F2v du côté mesuré ±700 Hz
ET corridor des ancrages V1/V2 ±450 Hz (±900/±600 Hz pour F3).
Centres d'occlusion : covtl 0,535 s (fixe, validé creux d'énergie) ; vtl 0,2625 s
(fichier .seg : fermeture 75 ms après silence 50 ms + V1 175 ms).
"""
import json
import numpy as np
import pandas as pd
from scipy import stats
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

BASE = "/home/z/my-project/download/ohman75"
LIBS = {
    "covtl": {"dir": f"{BASE}/bibliotheque_ohman75", "tc": 0.535,
              "w_v1": (0.31, 0.43), "w_v2": (0.65, 0.80)},
    "vtl":   {"dir": f"{BASE}/bibliotheque_vtl75", "tc": 0.2625,
              "w_v1": (0.10, 0.21), "w_v2": (0.35, 0.46)},
}
VOYELLES = "aeiou"
FRONT = {"i", "e"}     # -> [gp] palatale ; a,o,u -> [gv] vélaire (prescription)
DEMI_OCCL = 0.0375     # occlusion 75 ms (manifeste) -> demi-fenêtre 37,5 ms
GARDE = {"F2": (700.0, 450.0), "F3": (900.0, 600.0)}   # (bande côté, corridor ancrages)


def med_fen(df, col, t0, t1):
    w = df[(df.t_s >= t0) & (df.t_s <= t1)].dropna(subset=[col])
    return float(w[col].median()) if len(w) else np.nan


def garde(fc, f_anchor, f_v1, f_v2, formant):
    """Double garde anti-artefacts : bande du côté mesuré ± garde[0], corridor ± garde[1]."""
    if not np.isfinite(fc) or not np.isfinite(f_anchor):
        return np.nan, 1
    b_lo, b_hi = f_anchor - GARDE[formant][0], f_anchor + GARDE[formant][0]
    c_lo = min(f_v1, f_v2) - GARDE[formant][1]
    c_hi = max(f_v1, f_v2) + GARDE[formant][1]
    return (fc, 0) if (b_lo <= fc <= b_hi and c_lo <= fc <= c_hi) else (np.nan, 1)


def point_delta(df, col, tc, cote, formant, fv1, fv2):
    """Trame la plus proche de tc + cote*0.040, hors occlusion (tolérance 12 ms)."""
    cible = tc + cote * 0.040
    borne = tc + cote * (DEMI_OCCL + 0.002)   # la trame doit sortir de l'occlusion
    d = df.dropna(subset=[col])
    if not len(d):
        return np.nan, 1
    ok = d[(d.t_s <= borne) if cote < 0 else (d.t_s >= borne)]
    if not len(ok):
        return np.nan, 1
    i = (ok.t_s - cible).abs().idxmin()
    if abs(ok.loc[i, "t_s"] - cible) > 0.012:
        return np.nan, 1
    return garde(float(ok.loc[i, col]), fv1 if cote < 0 else fv2, fv1, fv2, formant)


def extraire_item(lib, cfg, item):
    df = pd.read_csv(f"{cfg['dir']}/formants/{item}_F123.csv")
    tc = cfg["tc"]
    v1, c, v2 = item.split("_")
    rec = {"chaine": lib, "item": item, "V1": v1, "C": c, "V2": v2}
    for formant, col in (("F2", "F2"), ("F3", "F3")):
        fv1 = med_fen(df, col, *cfg["w_v1"])
        fv2 = med_fen(df, col, *cfg["w_v2"])
        fc1, r1 = point_delta(df, col, tc, -1, formant, fv1, fv2)
        fc2, r2 = point_delta(df, col, tc, +1, formant, fv1, fv2)
        rec[f"{formant}v1"], rec[f"{formant}v2"] = fv1, fv2
        rec[f"{formant}c1"], rec[f"{formant}c2"] = fc1, fc2
        rec[f"rejet_{formant}c1"], rec[f"rejet_{formant}c2"] = r1, r2
        rec[f"{formant}centre"] = (fc1 + fc2) / 2 if np.isfinite(fc1) and np.isfinite(fc2) else np.nan
    lo = min(rec["F2v1"], rec["F2v2"]) - GARDE["F2"][1]
    hi = max(rec["F2v1"], rec["F2v2"]) + GARDE["F2"][1]
    m = df.dropna(subset=["F2"])
    rec["traj"] = [(t, f2) for t, f2 in zip(m.t_s, m.F2) if lo <= f2 <= hi]
    return rec


def ajuster_LE(points):
    P = [(x, y) for x, y in points if np.isfinite(x) and np.isfinite(y)]
    n = len(P)
    if n < 5:
        return {"n": n, "pente": np.nan, "intercept": np.nan, "se_pente": np.nan,
                "R2": np.nan, "F_locus": np.nan}
    x, y = np.array([p[0] for p in P]), np.array([p[1] for p in P])
    if np.ptp(x) < 1.0:      # valeurs de Fv identiques -> régression dégénérée
        return {"n": n, "pente": np.nan, "intercept": np.nan, "se_pente": np.nan,
                "R2": np.nan, "F_locus": np.nan}
    lr = stats.linregress(x, y)
    f2l = lr.intercept / (1 - lr.slope) if abs(1 - lr.slope) > 1e-3 else np.nan
    f2l = f2l if np.isfinite(f2l) and 250 <= f2l <= 3500 else np.nan
    return {"n": n, "pente": lr.slope, "intercept": lr.intercept,
            "se_pente": lr.stderr, "R2": lr.rvalue ** 2, "F_locus": f2l}


def groupes_de(r, vk):
    if r["C"] == "g":
        return ["gp" if r[vk] in FRONT else "gv", "g_pool"]
    return [r["C"]]


# ------------------------------------------------------------------ extraction
points_rows = []
for lib, cfg in LIBS.items():
    for a in VOYELLES:
        for c in "bdg":
            for u in VOYELLES:
                points_rows.append(extraire_item(lib, cfg, f"{a}_{c}_{u}"))
pts = pd.DataFrame([{k: v for k, v in r.items() if k != "traj"} for r in points_rows])
pts.to_csv(f"{BASE}/locus_equations_2x75_points.csv", index=False)

COTES = {"-40": ("v1", "c1", "V1"), "0": ("v2", "centre", "V2"), "+40": ("v2", "c2", "V2")}


def collecter(rows, lib, formant, dt):
    xkey, ysuffix, vk = COTES[dt]
    xcol, ycol = formant + xkey, f"{formant}{ysuffix}"
    par = {}
    for r in rows:
        if r["chaine"] != lib:
            continue
        for g in groupes_de(r, vk):
            par.setdefault(g, []).append((r[xcol], r[ycol]))
    return par


# ------------------------------------------------------------------ régressions
fits = []
for lib in LIBS:
    for formant in ("F2", "F3"):
        for dt in ("-40", "0", "+40"):
            for g, P in collecter(points_rows, lib, formant, dt).items():
                f = ajuster_LE(P)
                fits.append({"chaine": lib, "formant": formant, "delta_t_ms": dt,
                             "groupe": g, **f})
F = pd.DataFrame(fits)
F.to_csv(f"{BASE}/locus_equations_2x75.csv", index=False)

# ------------------------------------------------------------------ figures
COUL = {"b": "#1f77b4", "d": "#ff7f0e", "gp": "#2ca02c", "gv": "#d62728"}
MARK = {"b": "o", "d": "s", "gp": "^", "gv": "v"}
plt.rcParams.update({"font.family": "DejaVu Sans", "axes.unicode_minus": False})


def scatter_le(ax, P, g):
    xs = [p[0] for p in P if np.isfinite(p[0]) and np.isfinite(p[1])]
    ys = [p[1] for p in P if np.isfinite(p[0]) and np.isfinite(p[1])]
    res = ajuster_LE(P)
    fiable = (len(xs) >= 5 and np.isfinite(res["pente"]) and res["R2"] >= 0.15
              and np.isfinite(res["se_pente"]) and res["se_pente"] <= 0.45 * abs(res["pente"]))
    if fiable:
        xr = np.linspace(min(xs), max(xs), 50)
        ax.plot(xr, res["pente"] * xr + res["intercept"], color=COUL[g], lw=1.8, zorder=2)
        lab = f"{g} : a={res['pente']:.2f}±{res['se_pente']:.2f}  R²={res['R2']:.2f}  n={len(xs)}"
    elif len(xs) >= 5:
        lab = f"{g} : dispersion, LE non estimable (n={len(xs)})"
    else:
        lab = f"{g} : n={len(xs)}"
    ax.scatter(xs, ys, s=26, marker=MARK[g], color=COUL[g], alpha=0.75,
               edgecolor="white", linewidth=0.4, zorder=3, label=lab)
    if fiable and np.isfinite(res["F_locus"]):
        ax.scatter([res["F_locus"]], [res["F_locus"]], marker="D", s=55, color=COUL[g],
                   edgecolor="black", linewidth=0.8, zorder=4)


# --- Figure 6 : LE F2, 2 chaînes x 3 points prescrits
fig, axes = plt.subplots(2, 3, figsize=(15.2, 9.4), sharex=True, sharey=True)
for i, lib in enumerate(LIBS):
    for j, dt in enumerate(("-40", "0", "+40")):
        ax = axes[i, j]
        for g in ("b", "d", "gp", "gv"):
            P = collecter(points_rows, lib, "F2", dt).get(g, [])
            scatter_le(ax, P, g)
        ax.plot([500, 2600], [500, 2600], ls="--", lw=0.8, color="gray", zorder=1)
        ax.set_xlim(600, 2450); ax.set_ylim(400, 2600)
        titre = {"-40": "Δt = −40 ms (côté V1, avant fermeture)",
                 "0": "Δt = 0 ms (centre d'occlusion, estimé)",
                 "+40": "Δt = +40 ms (côté V2, après relâchement)"}[dt]
        ax.set_title(f"{lib}-pipeline — {titre}", fontsize=10.5)
        if i == 1: ax.set_xlabel("F2 de la voyelle F2v (Hz)", fontsize=10)
        if j == 0: ax.set_ylabel("F2 consonantique F2c (Hz)", fontsize=10)
        ax.legend(fontsize=6.8, loc="upper left", framealpha=0.9)
        ax.grid(alpha=0.25, lw=0.4)
fig.suptitle("Équations du locus F2v–F2c — prescriptions Berthommier (Interspeech 2025) : "
             "Δt = 0 et ±40 ms du centre d'occlusion, /g/ ventilé [gp]/[gv]\n"
             "losange = fréquence de locus F2L = b/(1−a) ; tirets = diagonale F2c = F2v",
             fontsize=12)
fig.tight_layout(rect=(0, 0, 1, 0.945))
fig.savefig(f"{BASE}/fig6_LE_F2_2x75.png", dpi=200); plt.close(fig)

# --- Figure 7 : trajectoires F2 en S + 5 points clés
HIGHLIGHTS = ["a_b_i", "i_b_a", "a_d_i", "a_g_i", "o_b_u", "u_g_e"]
COULH = dict(zip(HIGHLIGHTS, ["#1f77b4", "#ff7f0e", "#2ca02c", "#d62728",
                              "#9467bd", "#8c564b"]))
fig, axes = plt.subplots(1, 2, figsize=(13.6, 5.8), sharey=True)
for i, lib in enumerate(LIBS):
    ax = axes[i]; cfg = LIBS[lib]; tc = cfg["tc"]
    for r in points_rows:
        if r["chaine"] != lib:
            continue
        ts = [(t - tc) * 1000 for t, _ in r["traj"]]
        fs = [f for _, f in r["traj"]]
        hl = r["item"] in HIGHLIGHTS
        ax.plot(ts, fs, color=COULH.get(r["item"], "0.62"), lw=1.7 if hl else 0.5,
                alpha=0.95 if hl else 0.30, zorder=3 if hl else 1.5,
                label=r["item"] if hl else None)
    for item in HIGHLIGHTS:
        r = next(x for x in points_rows if x["chaine"] == lib and x["item"] == item)
        tv1 = (np.mean(cfg["w_v1"]) - tc) * 1000
        tv2 = (np.mean(cfg["w_v2"]) - tc) * 1000
        xy = [(tv1, r["F2v1"]), (-40, r["F2c1"]), (0, r["F2centre"]),
              (40, r["F2c2"]), (tv2, r["F2v2"])]
        ax.scatter([x for x, _ in xy], [y for _, y in xy], s=44,
                   color=COULH[item], edgecolor="black", linewidth=0.7, zorder=5)
    ax.axvspan(-37.5, 37.5, color="0.88", alpha=0.6, zorder=0.5)
    ax.axvline(0, color="gray", ls="--", lw=1)
    ax.set_xlim(-260, 260); ax.set_ylim(500, 2750)
    ax.set_title(f"{lib}-pipeline (75 trajectoires)", fontsize=11)
    ax.set_xlabel("t − centre d'occlusion (ms)", fontsize=10)
    if i == 0:
        ax.set_ylabel("F2 (Hz)", fontsize=10); ax.legend(fontsize=8, loc="upper left")
    ax.grid(alpha=0.25, lw=0.4)
fig.text(0.5, 0.005, "bande grisée = occlusion (75 ms) ; gros points = 5 points clés "
          "(F2v1, F2c1, centre, F2c2, F2v2) ; traits fins gris = 75 trajectoires filtrées",
          ha="center", fontsize=7.5, color="dimgray")
fig.suptitle("Trajectoires F2 « en S » des VCV — 5 points clés (Berthommier 2025) : "
             "F2v1, F2c1(−40 ms), centre, F2c2(+40 ms), F2v2", fontsize=12)
fig.tight_layout(rect=(0, 0.02, 1, 0.95))
fig.savefig(f"{BASE}/fig7_trajectoires_S_2x75.png", dpi=200); plt.close(fig)

# --- Figure 8 : LE F3 aux points mesurables Δt = ±40
fig, axes = plt.subplots(2, 2, figsize=(11.8, 9.0), sharex=True, sharey=True)
for i, lib in enumerate(LIBS):
    for j, dt in enumerate(("-40", "+40")):
        ax = axes[i, j]
        for g in ("b", "d", "gp", "gv"):
            P = collecter(points_rows, lib, "F3", dt).get(g, [])
            scatter_le(ax, P, g)
        ax.plot([1500, 3500], [1500, 3500], ls="--", lw=0.8, color="gray", zorder=1)
        ax.set_xlim(1750, 3200); ax.set_ylim(1500, 3400)
        ax.set_title(f"{lib}-pipeline — "
                     f"{'Δt = −40 ms (V1)' if dt == '-40' else 'Δt = +40 ms (V2)'}", fontsize=10.5)
        if i == 1: ax.set_xlabel("F3 de la voyelle F3v (Hz)", fontsize=10)
        if j == 0: ax.set_ylabel("F3 consonantique F3c (Hz)", fontsize=10)
        ax.legend(fontsize=6.8, loc="upper left", framealpha=0.9)
        ax.grid(alpha=0.25, lw=0.4)
fig.suptitle("Équations du locus F3v–F3c aux points Δt = ±40 ms (l'article calcule "
             "les LE pour F2 et F3)", fontsize=12)
fig.tight_layout(rect=(0, 0, 1, 0.96))
fig.savefig(f"{BASE}/fig8_LE_F3_2x75.png", dpi=200); plt.close(fig)

# --- Figure 9 : synthèse des fréquences de locus
fig, ax = plt.subplots(figsize=(9.8, 5.6))
xt = {"-40": 0, "0": 1, "+40": 2}
YLIM = (300, 2500)
k = 0
for _, f in F[(F.formant == "F2") & F.F_locus.notna() & (~F.groupe.isin(["g_pool"]))].iterrows():
    if not (YLIM[0] <= f.F_locus <= YLIM[1]):
        continue
    x = xt[f.delta_t_ms] + (0.0 if f.chaine == "covtl" else 0.17)
    ax.scatter(x, f.F_locus, s=56, marker=MARK[f.groupe], color=COUL[f.groupe],
               alpha=0.95 if f.chaine == "covtl" else 0.55,
               edgecolor="black" if f.chaine == "covtl" else COUL[f.groupe], linewidth=0.8,
               zorder=3)
    dy = 25 if k % 2 == 0 else -55      # étagement vertical des étiquettes
    ax.text(x + 0.06, f.F_locus + dy, f"{f.F_locus:.0f}", fontsize=6.5, ha="left")
    k += 1
ax.axhline(1700, ls="--", color="dimgray", lw=1.1)
ax.text(2.46, 1700, "locus alvéolaire\n≈ 1700 Hz (Öhman 1966)", fontsize=7.5,
        color="dimgray", va="center")
ax.set_xticks([0, 1, 2])
ax.set_xticklabels(["Δt = −40 ms\n(côté V1)", "Δt = 0 ms\n(centre, estimé)",
                    "Δt = +40 ms\n(côté V2)"])
ax.set_xlim(-0.4, 3.0); ax.set_ylim(*YLIM)
ax.set_ylabel("Fréquence de locus F2L = b/(1−a) (Hz)")
ax.set_title("Fréquences de locus F2L par occlusive, chaîne et point prescrit — "
             "pleins : covtl, pâles : vtl")
for g in COUL:
    ax.scatter([], [], marker=MARK[g], color=COUL[g], label=g)
ax.legend(fontsize=9, loc="upper right", title="groupe")
ax.grid(alpha=0.3, lw=0.4, axis="y")
fig.tight_layout()
fig.savefig(f"{BASE}/fig9_locus_F2L_2x75.png", dpi=200); plt.close(fig)

# ------------------------------------------------------------------ résumé JSON
n_rejets = int(pts[[c for c in pts.columns if c.startswith("rejet")]].sum().sum())
res = {
    "protocole": {
        "prescriptions": ("Berthommier (2025) Interspeech — LE F2v–F2c aux points "
                          "Δt = 0 ms (centre d'occlusion) et Δt = 40 ms ; miroir VC à "
                          "Δt = −40 ms ajouté ; /g/ ventilé [gp] antérieure (i,e) / "
                          "[gv] postérieure (a,o,u) ; LE calculées pour F2 et F3."),
        "mesure": "LPC 16 kHz, fenêtre 25 ms, pas 10 ms — CSV formants des deux bibliothèques",
        "points": ("F2v1/F2v2 : médiane sur fenêtres stables ; F2c1/F2c2 : trame la plus "
                   "proche de Δt = ±40 ms hors occlusion (tolérance 12 ms) ; F2 centre : "
                   "interpolation linéaire entre F2c1 et F2c2 (fermeture inaudible)"),
        "garde": ("double garde anti-artefacts : bande du côté mesuré (F2v±700 Hz ; "
                  "F3v±900 Hz) et corridor des ancrages V1/V2 (±450 Hz ; F3 ±600 Hz)"),
        "centres_occlusion_s": {"covtl": 0.535, "vtl": 0.2625},
        "occlusion_ms": 75,
        "rejets_garde": n_rejets,
    },
    "fits": fits,
}
with open(f"{BASE}/locus_equations_2x75.json", "w", encoding="utf-8") as fh:
    json.dump(res, fh, ensure_ascii=False, indent=1, allow_nan=True)

pd.set_option("display.width", 200)
print(pts[["F2v1", "F2c1", "F2centre", "F2c2", "F2v2"]].describe().round(0).to_string())
print("\n--- LE F2 ---")
print(F[F.formant == "F2"].round(3).to_string(index=False))
print("\n--- LE F3 (résumé) ---")
print(F[F.formant == "F3"][["chaine", "delta_t_ms", "groupe", "n", "pente", "R2",
                            "F_locus"]].round(3).to_string(index=False))
print("\nrejets garde :", n_rejets)
print("figures : fig6_LE_F2_2x75.png, fig7_trajectoires_S_2x75.png, "
      "fig8_LE_F3_2x75.png, fig9_locus_F2L_2x75.png")
