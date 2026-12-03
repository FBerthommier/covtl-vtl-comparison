#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Post-traitement de la campagne étendue « Öhman — 9 voyelles » (2 × 243 items).

1. Intègre les sorties (.tract/.wav[/.seg/.ges]) dans les bibliothèques :
   - bibliotheque_ohman9v/  : chaîne covtl-pipeline (vtl-synth, locuteur JD3)
   - bibliotheque_vtl9v/    : chaîne vtl-pipeline classique (.seg→.ges→.tract→.wav)
   Mêmes conditions que la campagne Öhman-75 : V1 175 ms, occlusion 75 ms,
   V2 175 ms, silences 50 ms ; jeu de voyelles étendu a e i o u y E O 2.
   Vidéos non générées (campagne d'analyse des équations du locus).
2. Spectrogrammes + trajectoires F1-F3 (LPC 16 kHz, 25 ms/10 ms) + CSV + métriques.
3. Manifestes (auditabilité) + index.html (restitution : audio, spectrogrammes).

Usage : python3 campaign_postprocess_9v.py covtl|vtl [<début> <fin>]
   (sans bornes : consolidation manifeste + index seulement)
"""
from __future__ import annotations

import datetime
import json
import shutil
import sys
import wave
from pathlib import Path

import numpy as np
import scipy.signal as sg
from scipy.linalg import solve_toeplitz
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from vtl_synth.core.constants import VOWEL_TARGETS, CONSONANT_TARGETS

BASE = Path("/home/z/my-project/download/ohman75")
STG = {"covtl": Path("/tmp/campagne9v"), "vtl": Path("/tmp/mirror9v")}
LIB = {"covtl": BASE / "bibliotheque_ohman9v", "vtl": BASE / "bibliotheque_vtl9v"}
VOY, CONS = "aeiouyEO2", "bdg"
IDS = [f"{v1}_{c}_{v2}" for v1 in VOY for c in CONS for v2 in VOY]
DATE = "2026-12-03"
OUTIL = {
    "covtl": ("vtl-synth (covtl-synth 1.2.4 / covtl 1.2.6, locuteur JD3, "
              "tract 400 Hz, wav 44,1 kHz) — campagne sans vidéo (analyse locus)"),
    "vtl": ("vtl-pipeline 0.1.0 (VocalTractLab 2.3, backend quantling, "
            "locuteur JD3) : .seg → .ges → .tract → .wav — campagne sans "
            "vidéo (analyse locus)"),
}
COULEURS_V1 = {"a": "#c0392b", "e": "#e67e22", "i": "#1f6fb2", "o": "#8e44ad",
               "u": "#2ca25f", "y": "#16a085", "E": "#d35400", "O": "#7f8c8d",
               "2": "#9b59b6"}
DOSSIERS = ("wav", "tract", "spectro", "formants", "seg")

# ------------------------------------------------------------------ wav + LPC
def lire_wav(path: Path):
    with wave.open(str(path), "rb") as w:
        fs = w.getframerate()
        x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(float)
        if w.getnchannels() == 2:
            x = x[::2]
    return x / 32768.0, fs

def formants_lpc(x, fs):
    y = sg.resample_poly(x, 160, 441) if fs == 44100 else x
    fs2 = 16000
    nfft, hop, ordre = 400, 160, 16
    fen = np.hamming(nfft)
    t, F1, F2, F3, rms = [], [], [], [], []
    for i in range(0, len(y) - nfft, hop):
        trame = y[i:i + nfft] * fen
        t.append((i + nfft / 2) / fs2)
        rms.append(float(np.sqrt(np.mean(trame ** 2))))
        r = np.array([np.sum(trame[: nfft - k] * trame[k:]) for k in range(ordre + 1)])
        if r[0] <= 1e-8:
            F1.append(np.nan); F2.append(np.nan); F3.append(np.nan)
            continue
        try:
            a = solve_toeplitz((r[:-1], r[:-1]), r[1:])
        except Exception:
            F1.append(np.nan); F2.append(np.nan); F3.append(np.nan)
            continue
        racines = np.roots(np.concatenate(([1.0], -a)))
        freqs = sorted(np.angle(z) / (2 * np.pi) * fs2 for z in racines
                       if np.angle(z) > 0.03)
        freqs = [f for f in freqs if 70.0 < f < 7900.0]
        f123 = (freqs + [np.nan, np.nan, np.nan])[:3]
        F1.append(f123[0]); F2.append(f123[1]); F3.append(f123[2])
    return (np.array(t), np.array(F1), np.array(F2), np.array(F3), np.array(rms))

def centres_voyelles(t, F2, rms):
    seuil = 0.12 * np.nanmax(rms) if np.nanmax(rms) > 0 else 1.0
    vois = rms > seuil
    tranches, debut = [], None
    for i, v in enumerate(vois):
        if v and debut is None:
            debut = i
        elif not v and debut is not None:
            tranches.append((debut, i)); debut = None
    if debut is not None:
        tranches.append((debut, len(vois)))
    tranches = [tr for tr in tranches if tr[1] - tr[0] >= 6]
    if len(tranches) >= 2:
        c1 = (tranches[0][0] + tranches[0][1]) // 2
        c2 = (tranches[-1][0] + tranches[-1][1]) // 2
    else:
        idx = np.where(~np.isnan(F2))[0]
        if len(idx) < 10:
            raise ValueError("pas assez de trames voisées")
        c1, c2 = idx[max(0, len(idx) // 6)], idx[-max(1, len(idx) // 6)]
    return c1, c2

# ------------------------------------------------------------------ figure/CSV par item
def figure_item(wav_path: Path, png_path: Path, csv_path: Path, iid: str,
                chaine: str):
    x, fs = lire_wav(wav_path)
    t, F1, F2, F3, rms = formants_lpc(x, fs)
    masque = ~np.isnan(F2)
    lignes = ["t_s,F1,F2,F3"]
    for ti, f1, f2, f3 in zip(t, F1, F2, F3):
        lignes.append(f"{ti:.3f},{f1:.0f},{f2:.0f},{f3:.0f}")
    csv_path.write_text("\n".join(lignes), encoding="utf-8")

    fig, ax = plt.subplots(figsize=(7.0, 3.8), dpi=300)
    ax.specgram(x, NFFT=1024, Fs=fs, noverlap=896, cmap="gray_r",
                xextent=(0, len(x) / fs), vmin=-140)
    for F, c, lb in ((F1, "#1f6fb2", "F1"), (F2, "#c0392b", "F2"),
                     (F3, "#2ca25f", "F3")):
        ax.plot(t[masque], F[masque], color=c, lw=1.8, label=lb)
    ax.set_xlim(0, len(x) / fs); ax.set_ylim(0, 4000)
    ax.set_xlabel("temps (s)"); ax.set_ylabel("fréquence (Hz)")
    v1, c, v2 = iid.split("_")
    ax.set_title(f"{chaine} (JD3) :  {v1} {c} {v2}   —   "
                 "spectrogramme + F1-F3 (LPC)", fontsize=10.5, fontweight="bold")
    ax.legend(loc="upper right", fontsize=8, ncols=3)
    fig.tight_layout(); fig.savefig(png_path, bbox_inches="tight"); plt.close(fig)

    c1, c2 = centres_voyelles(t, F2, rms)
    return {
        "F1_V1_hz": round(float(F1[c1]), 0), "F2_V1_hz": round(float(F2[c1]), 0),
        "F3_V1_hz": round(float(F3[c1]), 0),
        "F1_V2_hz": round(float(F1[c2]), 0), "F2_V2_hz": round(float(F2[c2]), 0),
        "F3_V2_hz": round(float(F3[c2]), 0),
        "F2_min_hz": round(float(np.nanmin(F2[masque])), 0),
        "F2_max_hz": round(float(np.nanmax(F2[masque])), 0),
        "delta_F2_hz": round(abs(float(F2[c2]) - float(F2[c1])), 0),
        "duree_s": round(len(x) / fs, 2),
    }

# ------------------------------------------------------------------ manifestes
def cibles_covtl():
    """Cibles polaires réellement utilisées par le moteur (constants.py)."""
    voy = {v: {"rho": round(r, 3), "theta_deg": round(np.degrees(th), 1)}
           for v, (r, th) in VOWEL_TARGETS.items() if v in VOY}
    cons = {}
    for c, (r, th, sel) in CONSONANT_TARGETS.items():
        if c in CONS:
            cons[c] = {"rho": round(r, 3), "theta_deg": round(np.degrees(th), 1),
                       "selecteurs": sel}
    cons["g"]["cible"] = ("dynamique : palatale [gp] avant voyelle antérieure, "
                          "vélaire [gv] sinon")
    return voy, cons

def construire_manifeste(chaine: str, res: dict, echecs: list) -> dict:
    if chaine == "covtl":
        voy, cons = cibles_covtl()
    else:
        voy, cons = None, None
    data = {
        "campagne": "Öhman étendu — 9 voyelles (243 items)",
        "corpus": ("V1CV2 étendu — extension du corpus d'Öhman (1966), JASA 39(1), "
                   "151-168 : 9 voyelles SAMPA a e i o u y E O 2 × 3 occlusives "
                   "b d g × 9 voyelles = 243 items par chaîne (remplace les résultats "
                   "à 5 voyelles pour les équations du locus)"),
        "protocole_superposition": ("Berthommier (2025), Interspeech — Articulatory "
                                    "modeling of the S-shaped F2 trajectories "
                                    "(arXiv:2505.22455)"),
        "outil": OUTIL[chaine],
        "speaker": "JD3 (VocalTractLab)",
        "durees_ms": {"V1": 175, "occlusion": 75, "V2": 175,
                      "silences_init_fin": 50},
        "videos": "non générées — campagne d'analyse des équations du locus "
                  "(restitution vidéo assurée par les bibliothèques Öhman-75)",
        "date_creation": DATE,
        "campagne_complete": {
            "date": DATE, "outil": OUTIL[chaine],
            "commande": ('vtl-synth run "{V1}{C}{V2}" --phonetic --label {id} '
                         "--tvoy 175 --tcons 75 --no-video -o <bibliotheque>"
                         if chaine == "covtl" else
                         "write_seg_file([V1, C, V2], [0.175, 0.075, 0.175]) → "
                         "segment_to_gestural_score → gestural_to_tract → "
                         "tract_to_audio"),
            "items_simules": len(res), "echecs": echecs,
        },
    }
    if voy:
        data["cibles_voyelles"] = voy
        data["cibles_occlusives"] = cons
    data["items"] = []
    for iid in IDS:
        v1, c, v2 = iid.split("_")
        item = {
            "id": iid, "V1": v1, "C": c, "V2": v2,
            "fichiers": {
                "wav": f"wav/{iid}.wav",
                "tract": f"tract/{iid}.tract",
                "spectro_simulation": f"spectro/{iid}_sim.png",
                "formants": f"formants/{iid}_F123.csv",
            },
            "statut": "simule" if iid in res else "echec",
            "date_lancement": DATE if iid in res else None,
            "metriques": res.get(iid),
        }
        if chaine == "vtl":
            item["fichiers"]["seg"] = f"seg/{iid}.seg"
            item["fichiers"]["ges"] = f"seg/{iid}.ges"
        data["items"].append(item)
    return data

# ------------------------------------------------------------------ index.html
def construire_index(chaine: str, data: dict) -> None:
    racine = LIB[chaine]
    css = """body{font-family:Georgia,serif;margin:24px auto;max-width:1150px;color:#22303a}
header h1{color:#17364f;font-size:1.4em} header p{color:#5b6b77}
.filtres button{margin:2px 6px;padding:5px 12px;border:1px solid #9db2c4;background:#eef4f9;
border-radius:14px;cursor:pointer} .filtres button.actif{background:#1f6fb2;color:#fff}
.grille{display:flex;flex-wrap:wrap;gap:10px}
.carte{border:1px solid #c9d4dc;border-radius:8px;padding:10px;width:260px;background:#fbfdff}
.carte h3{margin:2px 0;color:#17364f}
.meta{font-size:.78em;color:#5b6b77} .statut{font-size:.75em;color:#b35c0a}
.mini{width:100%;border:1px solid #c9d4dc;border-radius:4px}
.att{font-size:.75em;color:#8795a1} audio{width:100%;height:30px;margin-top:6px}"""
    cartes = []
    for it in data["items"]:
        iid = it["id"]
        f = it["fichiers"]
        m = it.get("metriques") or {}
        f2 = (f"F2 {m['F2_V1_hz']:.0f} → {m['F2_V2_hz']:.0f} Hz · "
              f"Δ {m['delta_F2_hz']:.0f} Hz" if m else "métriques à calculer")
        audio = (f'<audio controls preload="none" src="{f["wav"]}"></audio>'
                 if (racine / f["wav"]).exists()
                 else '<span class="att">audio à générer</span>')
        img = (f'<img class="mini" src="{f["spectro_simulation"]}" alt="{iid}" '
               f'loading="lazy"/>'
               if (racine / f["spectro_simulation"]).exists()
               else '<div class="att">spectrogramme à générer</div>')
        cartes.append(
            f'<div class="carte" data-c="{it["C"]}">'
            f'<h3>{iid.replace("_", "·")}</h3><p class="meta">{f2}</p>'
            f'<p class="statut">{it["statut"]}</p>{img}{audio}</div>')
    html = f"""<!DOCTYPE html><html lang="fr"><head><meta charset="utf-8">
<title>Bibliothèque Öhman étendu — 9 voyelles ({chaine}-pipeline)</title>
<style>{css}</style></head><body>
<header><h1>Bibliothèque « Öhman étendu — 9 voyelles » — 243 simulations V1CV2
({chaine}-pipeline)</h1>
<p>Corpus : extension d'Öhman (1966), JASA 39(1), 151-168 — 9 voyelles SAMPA
a e i o u y E O 2 × 3 occlusives × 9 · protocole : Berthommier (2025),
Interspeech (arXiv:2505.22455) · locuteur JD3 · V1 175 ms / C 75 ms / V2 175 ms ·
vidéos non générées (campagne d'analyse des équations du locus).</p>
<div class="filtres"><button data-c="*" class="actif">tout (243)</button>
<button data-c="b">/b/ (81)</button><button data-c="d">/d/ (81)</button>
<button data-c="g">/g/ (81)</button></div></header>
<div class="grille">{''.join(cartes)}</div>
<script>document.querySelectorAll('.filtres button').forEach(b=>b.onclick=()=>{{
document.querySelectorAll('.filtres button').forEach(x=>x.classList.remove('actif'));
b.classList.add('actif');const c=b.dataset.c;
document.querySelectorAll('.carte').forEach(k=>{{
k.style.display=(c==='*'||k.dataset.c===c)?'':'none';}});}});
</script></body></html>"""
    (racine / "index.html").write_text(html, encoding="utf-8")

# ------------------------------------------------------------------ post
def post(chaine: str, a: int | None = None, b: int | None = None):
    racine = LIB[chaine]
    staging = STG[chaine]
    for d in DOSSIERS:
        (racine / d).mkdir(parents=True, exist_ok=True)
    # métriques persistantes (reprise incrémentale par tranches)
    mpath = racine / "metrics_partiels.json"
    res = json.loads(mpath.read_text(encoding="utf-8")) if mpath.exists() else {}
    if a is None:
        a, b = 0, 0            # consolidation seule
    for iid in IDS[a:b]:
        if iid in res:
            continue
        wav = staging / f"{iid}.wav"
        if not wav.exists():
            continue
        for ext, dossier in (("wav", "wav"), ("tract", "tract"),
                             ("seg", "seg"), ("ges", "seg")):
            src = staging / f"{iid}.{ext}"
            if src.exists():
                shutil.copy2(src, racine / dossier / f"{iid}.{ext}")
        try:
            res[iid] = figure_item(racine / "wav" / f"{iid}.wav",
                                   racine / "spectro" / f"{iid}_sim.png",
                                   racine / "formants" / f"{iid}_F123.csv",
                                   iid, f"{chaine}-pipeline")
            mpath.write_text(json.dumps(res, ensure_ascii=False),
                              encoding="utf-8")
        except Exception as exc:
            print(f"{iid}\tPOST FAIL\t{exc}", flush=True)
    echecs = [i for i in IDS if i not in res and not (staging / f"{i}.wav").exists()]
    data = construire_manifeste(chaine, res, echecs)
    (racine / "manifest.json").write_text(
        json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    construire_index(chaine, data)
    print(f"[{chaine}] traités : {len(res)} / {len(IDS)} · échecs : {echecs}")
    if len(res) == len(IDS):
        mpath.unlink(missing_ok=True)      # consolidation finale : ménage

if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1] not in ("covtl", "vtl"):
        raise SystemExit(__doc__)
    ch = sys.argv[1]
    if len(sys.argv) >= 4:
        post(ch, int(sys.argv[2]), int(sys.argv[3]))
    else:
        post(ch)
