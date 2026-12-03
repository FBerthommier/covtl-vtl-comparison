#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Équations du locus (LE) du corpus étendu « Öhman — 9 voyelles » (2×243 VCV),
tracées selon les prescriptions de Berthommier (Interspeech 2025,
arXiv:2505.22455), avec PLUS DE VOYELLES afin de remplacer les résultats
5-voyelles et de permettre la comparaison VTL vs covtl :

  - LE linéaires : F2c (à Δt fixé du centre d'occlusion) régressé sur F2v
    (voyelle stable), points prescrits Δt = 0 ms et Δt = 40 ms, miroir VC
    Δt = −40 ms côté V1 ;
  - /g/ ventilé [gp] palatale (voyelles antérieures i e E y 2) / [gv] vélaire
    (voyelles postérieures a O o u), plus regroupement /g/ poolé ;
  - NOUVEAU (rendu possible par les 9 voyelles) : équation du locus EN S pour
    le /g/ regroupé — ajustement sigmoïde F2c = L_arr + (L_av − L_arr)·
    sig((F2v − F0)/w), dont les deux asymptotes sont les deux loci
    (vélaire bas, palatal haut) — tracée pour les deux chaînes aux trois Δt ;
  - F2 et F3 ; deux chaînes : covtl-pipeline (bibliotheque_ohman9v) et
    vtl-pipeline (bibliotheque_vtl9v).

Le F2 au centre d'occlusion n'est pas mesurable sur l'audio (silence / barre de
voisement de fermeture) : estimation par interpolation linéaire entre F2c1
(Δt = −40) et F2c2 (Δt = +40). Garde anti-artefacts double : bande F2v du côté
mesuré ±700 Hz ET corridor des ancrages V1/V2 ±450 Hz (±900/±600 Hz pour F3).
Centres d'occlusion : covtl 0,535 s (fixe, validé creux d'énergie) ; vtl
0,2625 s (fichier .seg : fermeture 75 ms après silence 50 ms + V1 175 ms).

Sorties (download/ohman75/) :
  locus_equations_2x243.csv          —  régressions linéaires (pente, R², F2L)
  locus_equations_2x243_S.csv        —  ajustements S (/g/ poolé, deux loci)
  locus_equations_2x243_points.csv   —  points par item
  locus_equations_2x243.json         —  protocole + fits + fits S
  fig6_LE_F2_2x243.png / _en.png     —  LE F2 (2 chaînes × 3 Δt) + S /g/ superposée
  fig7_trajectoires_S_2x243.png / fig7_S_trajectories_2x243_en.png
  fig8_LE_F3_2x243.png / _en.png
  fig9_locus_F2L_2x243.png / _en.png —  fréquences de locus + asymptotes S
  fig10_LE_S_g_2x243.png / _en.png   —  équation du locus EN S du /g/ (figure dédiée)
"""
import json

import numpy as np
import pandas as pd
from scipy import stats
from scipy.optimize import least_squares
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

BASE = "/home/z/my-project/download/ohman75"
LIBS = {
    "covtl": {"dir": f"{BASE}/bibliotheque_ohman9v", "tc": 0.535,
              "w_v1": (0.31, 0.43), "w_v2": (0.65, 0.80)},
    "vtl":   {"dir": f"{BASE}/bibliotheque_vtl9v", "tc": 0.2625,
              "w_v1": (0.10, 0.21), "w_v2": (0.35, 0.46)},
}
VOYELLES = "aeiouyEO2"          # 9 voyelles (extension du corpus Öhman-75)
FRONT = {"i", "e", "E", "y", "2"}   # antérieures -> [gp] ; a O o u -> [gv]
DEMI_OCCL = 0.0375              # occlusion 75 ms -> demi-fenêtre 37,5 ms
GARDE = {"F2": (700.0, 450.0), "F3": (900.0, 600.0)}


def med_fen(df, col, t0, t1):
    w = df[(df.t_s >= t0) & (df.t_s <= t1)].dropna(subset=[col])
    return float(w[col].median()) if len(w) else np.nan


def garde(fc, f_anchor, f_v1, f_v2, formant):
    if not np.isfinite(fc) or not np.isfinite(f_anchor):
        return np.nan, 1
    b_lo, b_hi = f_anchor - GARDE[formant][0], f_anchor + GARDE[formant][0]
    c_lo = min(f_v1, f_v2) - GARDE[formant][1]
    c_hi = max(f_v1, f_v2) + GARDE[formant][1]
    return (fc, 0) if (b_lo <= fc <= b_hi and c_lo <= fc <= c_hi) else (np.nan, 1)


def point_delta(df, col, tc, cote, formant, fv1, fv2):
    """Trame la plus proche de tc + cote*0.040, hors occlusion (tolérance 12 ms)."""
    cible = tc + cote * 0.040
    borne = tc + cote * (DEMI_OCCL + 0.002)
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
    if np.ptp(x) < 1.0:
        return {"n": n, "pente": np.nan, "intercept": np.nan, "se_pente": np.nan,
                "R2": np.nan, "F_locus": np.nan}
    lr = stats.linregress(x, y)
    f2l = lr.intercept / (1 - lr.slope) if abs(1 - lr.slope) > 1e-3 else np.nan
    f2l = f2l if np.isfinite(f2l) and 250 <= f2l <= 3500 else np.nan
    return {"n": n, "pente": lr.slope, "intercept": lr.intercept,
            "se_pente": lr.stderr, "R2": lr.rvalue ** 2, "F_locus": f2l}


def ajuster_LE_S(points):
    """Équation du locus EN S (sigmoïde) pour le /g/ regroupé :
    F2c = L_arr + (L_av − L_arr) · sig((F2v − F0)/w).
    Les deux asymptotes L_arr (locus vélaire, bas) et L_av (locus palatal,
    haut) sont les DEUX loci du /g/ (prescription Berthommier 2025)."""
    P = [(x, y) for x, y in points if np.isfinite(x) and np.isfinite(y)]
    n = len(P)
    vide = {"n": n, "L_arriere": np.nan, "L_avant": np.nan, "F0_inflexion": np.nan,
            "largeur_hz": np.nan, "R2": np.nan, "RMSE": np.nan}
    if n < 10 or np.ptp([p[0] for p in P]) < 400.0:
        return vide

    def f(p, t):
        lb, la, f0, w = p
        return lb + (la - lb) / (1 + np.exp(-np.clip((t - f0) / w, -60, 60)))

    x = np.array([p[0] for p in P])
    y = np.array([p[1] for p in P])
    milieu = (float(y.min()) + float(y.max())) / 2
    p0 = [float(np.percentile(y, 10)), float(np.percentile(y, 90)),
          float(np.median(x)), max(80.0, float(np.ptp(x)) / 6.0)]
    lo = [max(300.0, float(y.min()) - 150.0), milieu, float(x.min()) - 100.0, 40.0]
    hi = [milieu, min(3200.0, float(y.max()) + 150.0),
          float(x.max()) + 100.0, 1200.0]
    try:
        r = least_squares(lambda p: f(p, x) - y, p0, bounds=(lo, hi),
                          loss="huber", f_scale=120.0, max_nfev=6000)
    except Exception:
        return vide
    lb, la, f0, w = (float(v) for v in r.x)
    pred = f(r.x, x)
    ss_res = float(np.sum((pred - y) ** 2))
    ss_tot = float(np.sum((y - y.mean()) ** 2))
    r2 = 1 - ss_res / ss_tot if ss_tot > 1e-9 else np.nan
    return {"n": n, "L_arriere": round(lb, 0), "L_avant": round(la, 0),
            "F0_inflexion": round(f0, 0), "largeur_hz": round(w, 0),
            "R2": round(r2, 3), "RMSE": round(float(np.sqrt(ss_res / n)), 1)}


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
pts.to_csv(f"{BASE}/locus_equations_2x243_points.csv", index=False)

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
F.to_csv(f"{BASE}/locus_equations_2x243.csv", index=False)

# ------------------------------------------------------------------ LE en S (/g/ poolé, F2)
fits_S = []
for lib in LIBS:
    for dt in ("-40", "0", "+40"):
        P = collecter(points_rows, lib, "F2", dt).get("g_pool", [])
        fits_S.append({"chaine": lib, "delta_t_ms": dt, **ajuster_LE_S(P)})
FS = pd.DataFrame(fits_S)
FS.to_csv(f"{BASE}/locus_equations_2x243_S.csv", index=False)

# ------------------------------------------------------------------ figures
COUL = {"b": "#1f77b4", "d": "#ff7f0e", "gp": "#2ca02c", "gv": "#d62728"}
MARK = {"b": "o", "d": "s", "gp": "^", "gv": "v"}
HIGHLIGHTS = ["a_b_i", "i_b_a", "a_d_i", "a_g_i", "o_b_u", "u_g_e",
              "O_g_i", "u_g_y"]
COULH = dict(zip(HIGHLIGHTS, ["#1f77b4", "#ff7f0e", "#2ca02c", "#d62728",
                              "#9467bd", "#8c564b", "#e377c2", "#17becf"]))
plt.rcParams.update({"font.family": "DejaVu Sans", "axes.unicode_minus": False})

TXT = {
 "fr": {"F2v": "F2 de la voyelle F2v (Hz)", "F2c": "F2 consonantique F2c (Hz)",
         "F3v": "F3 de la voyelle F3v (Hz)", "F3c": "F3 consonantique F3c (Hz)",
         "t_rel": "t − centre d'occlusion (ms)", "F2": "F2 (Hz)",
         "dt": {"-40": "Δt = −40 ms (côté V1, avant fermeture)",
                "0": "Δt = 0 ms (centre d'occlusion, estimé)",
                "+40": "Δt = +40 ms (côté V2, après relâchement)"},
         "pipe": "chaîne", "leg_locus": "locus S /g/ : L vélaire {lb:.0f} / L palatale {la:.0f} Hz",
         "occl": "bande grisée = occlusion (75 ms) ; gros points = 5 points clés "
                 "(F2v1, F2c1, centre, F2c2, F2v2) ; traits fins = trajectoires",
         "f2l": "Fréquence de locus F2L = b/(1−a) (Hz)",
         "alv": "locus alvéolaire ≈ 1700 Hz (Öhman 1966)"},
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
TITRES = {
 "fr": {"f6": "Équations du locus F2v–F2c — corpus étendu 9 voyelles (2×243 VCV) : "
              "prescriptions Berthommier (Interspeech 2025), /g/ ventilé [gp]/[gv] "
              "et S sigmoïde du /g/ regroupé",
        "f6l": "losange = fréquence de locus F2L = b/(1−a) ; courbe épaisse = LE en S "
               "du /g/ regroupé (asymptotes = deux loci) ; tirets = diagonale F2c = F2v",
        "f7": "Trajectoires F2 « en S » des 243 VCV par chaîne — 5 points clés "
              "(Berthommier 2025) : F2v1, F2c1(−40 ms), centre, F2c2(+40 ms), F2v2",
        "f8": "Équations du locus F3v–F3c aux points Δt = ±40 ms (l'article calcule "
              "les LE pour F2 et F3)",
        "f9": "Fréquences de locus F2L par occlusive, chaîne et point prescrit — "
              "pleins : covtl, pâles : vtl ; étoiles : asymptotes du S /g/",
        "f10": "Équation du locus EN S du /g/ (243 points par chaîne) — sigmoïde "
               "à deux asymptotes = deux loci : vélaire (bas) et palatal (haut)"},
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


def trace_s(ax, P, t):
    """Points /g/ poolés (gris) + sigmoïde ajustée (courbe épaisse)."""
    pts = [(x, y) for x, y in P if np.isfinite(x) and np.isfinite(y)]
    res = ajuster_LE_S(P)
    if res["n"] >= 10 and np.isfinite(res["R2"]):
        xs = [p[0] for p in pts]
        xr = np.linspace(min(xs), max(xs), 200)
        lb, la, f0, w = (res["L_arriere"], res["L_avant"],
                         res["F0_inflexion"], res["largeur_hz"])
        yr = lb + (la - lb) / (1 + np.exp(-np.clip((xr - f0) / w, -60, 60)))
        ax.plot(xr, yr, color="#2c3e50", lw=3.0, zorder=5,
                label=t["leg_locus"].format(lb=lb, la=la))
        ax.scatter([p[0] for p in pts], [p[1] for p in pts], s=14, color="0.55",
                   alpha=0.45, zorder=2.5, linewidths=0)
    return res


for lang in ("fr", "en"):
    t, ti = TXT[lang], TITRES[lang]
    suf = "" if lang == "fr" else "_en"

    # --- fig6 : LE F2, 2 chaînes × 3 points prescrits + S /g/ superposée
    fig, axes = plt.subplots(2, 3, figsize=(15.2, 9.4), sharex=True, sharey=True)
    for i, lib in enumerate(LIBS):
        for j, dt in enumerate(("-40", "0", "+40")):
            ax = axes[i, j]
            for g in ("b", "d", "gp", "gv"):
                P = collecter(points_rows, lib, "F2", dt).get(g, [])
                scatter_le(ax, P, g)
            trace_s(ax, collecter(points_rows, lib, "F2", dt).get("g_pool", []), t)
            ax.plot([500, 2600], [500, 2600], ls="--", lw=0.8, color="gray", zorder=1)
            ax.set_xlim(500, 2450); ax.set_ylim(400, 2600)
            ax.set_title(f"{lib}-{t['pipe']} — {t['dt'][dt]}", fontsize=10.5)
            if i == 1: ax.set_xlabel(t["F2v"], fontsize=10)
            if j == 0: ax.set_ylabel(t["F2c"], fontsize=10)
            ax.legend(fontsize=6.2, loc="upper left", framealpha=0.9)
            ax.grid(alpha=0.25, lw=0.4)
    fig.suptitle(ti["f6"] + "\n" + ti["f6l"], fontsize=11.5)
    fig.tight_layout(rect=(0, 0, 1, 0.94))
    nom = "fig6_LE_F2_2x243.png" if lang == "fr" else "fig6_LE_F2_2x243_en.png"
    fig.savefig(f"{BASE}/{nom}", dpi=200); plt.close(fig)

    # --- fig7 : trajectoires F2 en S + points clés
    fig, axes = plt.subplots(1, 2, figsize=(13.6, 5.8), sharey=True)
    for i, lib in enumerate(LIBS):
        ax = axes[i]; cfg = LIBS[lib]; tc = cfg["tc"]
        for r in points_rows:
            if r["chaine"] != lib:
                continue
            ts = [(tt - tc) * 1000 for tt, _ in r["traj"]]
            fs = [f for _, f in r["traj"]]
            hl = r["item"] in HIGHLIGHTS
            ax.plot(ts, fs, color=COULH.get(r["item"], "0.62"),
                    lw=1.7 if hl else 0.4, alpha=0.95 if hl else 0.25,
                    zorder=3 if hl else 1.5, label=r["item"] if hl else None)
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
        ax.set_title(f"{lib}-{t['pipe']} (243 trajectoires)", fontsize=11)
        ax.set_xlabel(t["t_rel"], fontsize=10)
        if i == 0:
            ax.set_ylabel(t["F2"], fontsize=10); ax.legend(fontsize=7, loc="upper left")
        ax.grid(alpha=0.25, lw=0.4)
    fig.text(0.5, 0.005, t["occl"], ha="center", fontsize=7.5, color="dimgray")
    fig.suptitle(ti["f7"], fontsize=12)
    fig.tight_layout(rect=(0, 0.02, 1, 0.95))
    nom = ("fig7_trajectoires_S_2x243.png" if lang == "fr"
           else "fig7_S_trajectories_2x243_en.png")
    fig.savefig(f"{BASE}/{nom}", dpi=200); plt.close(fig)

    # --- fig8 : LE F3 aux points mesurables Δt = ±40
    fig, axes = plt.subplots(2, 2, figsize=(11.8, 9.0), sharex=True, sharey=True)
    for i, lib in enumerate(LIBS):
        for j, dt in enumerate(("-40", "+40")):
            ax = axes[i, j]
            for g in ("b", "d", "gp", "gv"):
                P = collecter(points_rows, lib, "F3", dt).get(g, [])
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
    nom = "fig8_LE_F3_2x243.png" if lang == "fr" else "fig8_LE_F3_2x243_en.png"
    fig.savefig(f"{BASE}/{nom}", dpi=200); plt.close(fig)

    # --- fig9 : synthèse des fréquences de locus + asymptotes S
    fig, ax = plt.subplots(figsize=(9.8, 5.6))
    xt = {"-40": 0, "0": 1, "+40": 2}
    YLIM = (300, 2500)
    k = 0
    for _, f in F[(F.formant == "F2") & F.F_locus.notna()
                  & (~F.groupe.isin(["g_pool"]))].iterrows():
        if not (YLIM[0] <= f.F_locus <= YLIM[1]):
            continue
        x = xt[f.delta_t_ms] + (0.0 if f.chaine == "covtl" else 0.17)
        ax.scatter(x, f.F_locus, s=56, marker=MARK[f.groupe], color=COUL[f.groupe],
                   alpha=0.95 if f.chaine == "covtl" else 0.55,
                   edgecolor="black" if f.chaine == "covtl" else COUL[f.groupe],
                   linewidth=0.8, zorder=3)
        dy = 25 if k % 2 == 0 else -55
        ax.text(x + 0.06, f.F_locus + dy, f"{f.F_locus:.0f}", fontsize=6.5, ha="left")
        k += 1
    for _, s in FS[FS.L_avant.notna()].iterrows():
        for lab, coul in (("L_avant", COUL["gp"]), ("L_arriere", COUL["gv"])):
            v = s[lab]
            if not (YLIM[0] <= v <= YLIM[1]):
                continue
            x = xt[s.delta_t_ms] + (0.0 if s.chaine == "covtl" else 0.17)
            ax.scatter(x, v, s=150, marker="*", color=coul,
                       edgecolor="#2c3e50", linewidth=0.9, zorder=4,
                       alpha=0.95 if s.chaine == "covtl" else 0.55)
    ax.axhline(1700, ls="--", color="dimgray", lw=1.1)
    ax.text(2.46, 1700, t["alv"], fontsize=7.5, color="dimgray", va="center")
    ax.set_xticks([0, 1, 2])
    ax.set_xticklabels([t["dt"]["-40"], t["dt"]["0"], t["dt"]["+40"]])
    ax.set_xlim(-0.4, 3.0); ax.set_ylim(*YLIM)
    ax.set_ylabel(t["f2l"])
    ax.set_title(ti["f9"])
    for g in COUL:
        ax.scatter([], [], marker=MARK[g], color=COUL[g], label=g)
    ax.scatter([], [], marker="*", color="black", label="S /g/ asymptotes")
    ax.legend(fontsize=8.5, loc="upper right", title="groupe")
    ax.grid(alpha=0.3, lw=0.4, axis="y")
    fig.tight_layout()
    nom = "fig9_locus_F2L_2x243.png" if lang == "fr" else "fig9_locus_F2L_2x243_en.png"
    fig.savefig(f"{BASE}/{nom}", dpi=200); plt.close(fig)

    # --- fig10 : équation du locus EN S du /g/ (figure dédiée)
    fig, axes = plt.subplots(2, 2, figsize=(13.2, 9.6), sharex=True, sharey=True)
    for i, lib in enumerate(LIBS):
        for j, dt in enumerate(("-40", "+40")):
            ax = axes[i, j]
            P = collecter(points_rows, lib, "F2", dt).get("g_pool", [])
            # coloration par la voyelle d'ancrage du point (x = F2v du côté ancré)
            xs, ys, cs = [], [], []
            for r in points_rows:
                if r["chaine"] != lib or r["C"] != "g":
                    continue
                x, y = r[f"F2{COTES[dt][0]}"], r[f"F2{COTES[dt][1]}"]
                if np.isfinite(x) and np.isfinite(y):
                    xs.append(x); ys.append(y)
                    cs.append(COUL["gp"] if r[COTES[dt][2]] in FRONT else COUL["gv"])
            ax.scatter(xs, ys, s=30, c=cs, alpha=0.75, edgecolor="white",
                       linewidth=0.4, zorder=3)
            res = ajuster_LE_S(P)
            if np.isfinite(res["R2"]):
                lb, la, f0, w = (res["L_arriere"], res["L_avant"],
                                  res["F0_inflexion"], res["largeur_hz"])
                xr = np.linspace(min(xs), max(xs), 200)
                yr = lb + (la - lb) / (1 + np.exp(-np.clip((xr - f0) / w, -60, 60)))
                ax.plot(xr, yr, color="#2c3e50", lw=3.0, zorder=5)
                ax.axhline(lb, color=COUL["gv"], ls="--", lw=1.4, alpha=0.85)
                ax.axhline(la, color=COUL["gp"], ls="--", lw=1.4, alpha=0.85)
                ax.text(0.02, 0.03,
                        f"n={res['n']}  ·  L vélaire {lb:.0f} Hz  ·  L palatale "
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
    nom = "fig10_LE_S_g_2x243.png" if lang == "fr" else "fig10_LE_S_g_2x243_en.png"
    fig.savefig(f"{BASE}/{nom}", dpi=200); plt.close(fig)

# ------------------------------------------------------------------ résumé JSON
n_rejets = int(pts[[c for c in pts.columns if c.startswith("rejet")]].sum().sum())
res = {
    "protocole": {
        "corpus": ("Öhman étendu — 9 voyelles SAMPA (a e i o u y E O 2) × 3 "
                   "occlusives (b d g) × 9 = 243 items par chaîne ; extension du "
                   "corpus Öhman-75, mêmes conditions (JD3, V1 175 ms, occlusion "
                   "75 ms, V2 175 ms) — remplace les résultats LE à 5 voyelles"),
        "prescriptions": ("Berthommier (2025) Interspeech — LE F2v–F2c aux points "
                          "Δt = 0 ms (centre d'occlusion) et Δt = 40 ms ; miroir VC "
                          "à Δt = −40 ms ; /g/ ventilé [gp] antérieure (i e E y 2) / "
                          "[gv] postérieure (a O o u) ; LE calculées pour F2 et F3 ; "
                          "NOUVEAU : équation du locus EN S du /g/ regroupé "
                          "(sigmoïde F2c = L_arr + (L_av−L_arr)·sig((F2v−F0)/w), "
                          "asymptotes = deux loci), rendue possible par les 9 voyelles"),
        "mesure": "LPC 16 kHz, fenêtre 25 ms, pas 10 ms — CSV formants des deux "
                  "bibliothèques 9 voyelles",
        "points": ("F2v1/F2v2 : médiane sur fenêtres stables ; F2c1/F2c2 : trame la "
                   "plus proche de Δt = ±40 ms hors occlusion (tolérance 12 ms) ; "
                   "F2 centre : interpolation linéaire entre F2c1 et F2c2"),
        "garde": ("double garde anti-artefacts : bande du côté mesuré (F2v±700 Hz ; "
                  "F3v±900 Hz) et corridor des ancrages V1/V2 (±450 Hz ; F3 ±600 Hz)"),
        "centres_occlusion_s": {"covtl": 0.535, "vtl": 0.2625},
        "occlusion_ms": 75,
        "rejets_garde": n_rejets,
    },
    "fits": fits,
    "fits_S": fits_S,
}
with open(f"{BASE}/locus_equations_2x243.json", "w", encoding="utf-8") as fh:
    json.dump(res, fh, ensure_ascii=False, indent=1, allow_nan=True)

pd.set_option("display.width", 200)
print(pts[["F2v1", "F2c1", "F2centre", "F2c2", "F2v2"]].describe().round(0).to_string())
print("\n--- LE F2 (linéaires, 9 voyelles) ---")
print(F[F.formant == "F2"].round(3).to_string(index=False))
print("\n--- LE en S du /g/ regroupé (F2) ---")
print(FS.round(1).to_string(index=False))
print("\n--- LE F3 (résumé) ---")
print(F[F.formant == "F3"][["chaine", "delta_t_ms", "groupe", "n", "pente", "R2",
                            "F_locus"]].round(3).to_string(index=False))
print("\nrejets garde :", n_rejets)
print("figures : fig6/fig7/fig8/fig9/fig10 (2x243) — versions fr + _en")
