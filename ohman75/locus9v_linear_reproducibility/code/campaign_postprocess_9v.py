#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Post-processing of the extended "Öhman — 9 vowels" campaign (2 × 243 items).

1. Integrates the outputs (.tract/.wav[/.seg/.ges]) into the libraries:
   - bibliotheque_ohman9v/  : covtl-pipeline chain (vtl-synth, JD3 speaker)
   - bibliotheque_vtl9v/    : classic vtl-pipeline chain (.seg→.ges→.tract→.wav)
   Same conditions as the Öhman-75 campaign: V1 175 ms, occlusion 75 ms,
   V2 175 ms, 50 ms silences ; extended vowel set a e i o u y E O 2.
   Videos not generated (locus-equation analysis campaign).
2. Spectrograms + F1-F3 trajectories (16 kHz LPC, 25 ms/10 ms) + CSV + metrics.
3. Manifests (auditability) + index.html (rendering: audio, spectrograms).

Usage: python3 campaign_postprocess_9v.py covtl|vtl [<start> <end>]
   (without bounds: manifest + index consolidation only)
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

BASE = Path(__file__).resolve().parents[2] / "extended_9v_libraries"          # delivered 9-vowel libraries (this repository)
STG = {"covtl": Path("/tmp/campagne9v"), "vtl": Path("/tmp/mirror9v")}
LIB = {"covtl": BASE / "bibliotheque_ohman9v", "vtl": BASE / "bibliotheque_vtl9v"}
VOY, CONS = "aeiouyEO2", "bdg"
IDS = [f"{v1}_{c}_{v2}" for v1 in VOY for c in CONS for v2 in VOY]
DATE = "2026-12-03"
TOOL = {
    "covtl": ("vtl-synth (covtl-synth 1.2.4 / covtl 1.2.6, JD3 speaker, "
              "tract 400 Hz, wav 44.1 kHz) — video-free campaign (locus analysis)"),
    "vtl": ("vtl-pipeline 0.1.0 (VocalTractLab 2.3, quantling backend, "
            "JD3 speaker): .seg → .ges → .tract → .wav — video-free "
            "campaign (locus analysis)"),
}
V1_COLORS = {"a": "#c0392b", "e": "#e67e22", "i": "#1f6fb2", "o": "#8e44ad",
             "u": "#2ca25f", "y": "#16a085", "E": "#d35400", "O": "#7f8c8d",
             "2": "#9b59b6"}
DIRS = ("wav", "tract", "spectro", "formants", "seg")

# ------------------------------------------------------------------ wav + LPC
def read_wav(path: Path):
    with wave.open(str(path), "rb") as w:
        fs = w.getframerate()
        x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(float)
        if w.getnchannels() == 2:
            x = x[::2]
    return x / 32768.0, fs

def lpc_formants(x, fs):
    y = sg.resample_poly(x, 160, 441) if fs == 44100 else x
    fs2 = 16000
    nfft, hop, order = 400, 160, 16
    win = np.hamming(nfft)
    t, F1, F2, F3, rms = [], [], [], [], []
    for i in range(0, len(y) - nfft, hop):
        frame = y[i:i + nfft] * win
        t.append((i + nfft / 2) / fs2)
        rms.append(float(np.sqrt(np.mean(frame ** 2))))
        r = np.array([np.sum(frame[: nfft - k] * frame[k:]) for k in range(order + 1)])
        if r[0] <= 1e-8:
            F1.append(np.nan); F2.append(np.nan); F3.append(np.nan)
            continue
        try:
            a = solve_toeplitz((r[:-1], r[:-1]), r[1:])
        except Exception:
            F1.append(np.nan); F2.append(np.nan); F3.append(np.nan)
            continue
        roots = np.roots(np.concatenate(([1.0], -a)))
        freqs = sorted(np.angle(z) / (2 * np.pi) * fs2 for z in roots
                       if np.angle(z) > 0.03)
        freqs = [f for f in freqs if 70.0 < f < 7900.0]
        f123 = (freqs + [np.nan, np.nan, np.nan])[:3]
        F1.append(f123[0]); F2.append(f123[1]); F3.append(f123[2])
    return (np.array(t), np.array(F1), np.array(F2), np.array(F3), np.array(rms))

def vowel_centers(t, F2, rms):
    threshold = 0.12 * np.nanmax(rms) if np.nanmax(rms) > 0 else 1.0
    voiced = rms > threshold
    segments, start = [], None
    for i, v in enumerate(voiced):
        if v and start is None:
            start = i
        elif not v and start is not None:
            segments.append((start, i)); start = None
    if start is not None:
        segments.append((start, len(voiced)))
    segments = [sgm for sgm in segments if sgm[1] - sgm[0] >= 6]
    if len(segments) >= 2:
        c1 = (segments[0][0] + segments[0][1]) // 2
        c2 = (segments[-1][0] + segments[-1][1]) // 2
    else:
        idx = np.where(~np.isnan(F2))[0]
        if len(idx) < 10:
            raise ValueError("not enough voiced frames")
        c1, c2 = idx[max(0, len(idx) // 6)], idx[-max(1, len(idx) // 6)]
    return c1, c2

# ------------------------------------------------------------------ figure/CSV per item
def figure_item(wav_path: Path, png_path: Path, csv_path: Path, iid: str,
                chain: str):
    x, fs = read_wav(wav_path)
    t, F1, F2, F3, rms = lpc_formants(x, fs)
    mask = ~np.isnan(F2)
    lines = ["t_s,F1,F2,F3"]
    for ti, f1, f2, f3 in zip(t, F1, F2, F3):
        lines.append(f"{ti:.3f},{f1:.0f},{f2:.0f},{f3:.0f}")
    csv_path.write_text("\n".join(lines), encoding="utf-8")

    fig, ax = plt.subplots(figsize=(7.0, 3.8), dpi=300)
    ax.specgram(x, NFFT=1024, Fs=fs, noverlap=896, cmap="gray_r",
                xextent=(0, len(x) / fs), vmin=-140)
    for F, c, lb in ((F1, "#1f6fb2", "F1"), (F2, "#c0392b", "F2"),
                     (F3, "#2ca25f", "F3")):
        ax.plot(t[mask], F[mask], color=c, lw=1.8, label=lb)
    ax.set_xlim(0, len(x) / fs); ax.set_ylim(0, 4000)
    ax.set_xlabel("time (s)"); ax.set_ylabel("frequency (Hz)")
    v1, c, v2 = iid.split("_")
    ax.set_title(f"{chain} (JD3) :  {v1} {c} {v2}   —   "
                 "spectrogram + F1-F3 (LPC)", fontsize=10.5, fontweight="bold")
    ax.legend(loc="upper right", fontsize=8, ncols=3)
    fig.tight_layout(); fig.savefig(png_path, bbox_inches="tight"); plt.close(fig)

    c1, c2 = vowel_centers(t, F2, rms)
    return {
        "F1_V1_hz": round(float(F1[c1]), 0), "F2_V1_hz": round(float(F2[c1]), 0),
        "F3_V1_hz": round(float(F3[c1]), 0),
        "F1_V2_hz": round(float(F1[c2]), 0), "F2_V2_hz": round(float(F2[c2]), 0),
        "F3_V2_hz": round(float(F3[c2]), 0),
        "F2_min_hz": round(float(np.nanmin(F2[mask])), 0),
        "F2_max_hz": round(float(np.nanmax(F2[mask])), 0),
        "delta_F2_hz": round(abs(float(F2[c2]) - float(F2[c1])), 0),
        "duration_s": round(len(x) / fs, 2),
    }

# ------------------------------------------------------------------ manifests
def covtl_targets():
    """Polar targets actually used by the engine (constants.py)."""
    voy = {v: {"rho": round(r, 3), "theta_deg": round(np.degrees(th), 1)}
           for v, (r, th) in VOWEL_TARGETS.items() if v in VOY}
    cons = {}
    for c, (r, th, sel) in CONSONANT_TARGETS.items():
        if c in CONS:
            cons[c] = {"rho": round(r, 3), "theta_deg": round(np.degrees(th), 1),
                       "selectors": sel}
    cons["g"]["target"] = ("dynamic: palatal [gp] before front vowel, "
                           "velar [gv] otherwise")
    return voy, cons

def build_manifest(chain: str, res: dict, failures: list) -> dict:
    if chain == "covtl":
        voy, cons = covtl_targets()
    else:
        voy, cons = None, None
    data = {
        "campaign": "Öhman extended — 9 vowels (243 items)",
        "corpus": ("Extended V1CV2 — extension of Öhman's corpus (1966), JASA 39(1), "
                   "151-168: 9 SAMPA vowels a e i o u y E O 2 × 3 stops "
                   "b d g × 9 vowels = 243 items per chain (replaces the 5-vowel "
                   "results for the locus equations)"),
        "superposition_protocol": ("Berthommier (2025), Interspeech — Articulatory "
                                   "modeling of the S-shaped F2 trajectories "
                                   "(arXiv:2505.22455)"),
        "tool": TOOL[chain],
        "speaker": "JD3 (VocalTractLab)",
        "durations_ms": {"V1": 175, "occlusion": 75, "V2": 175,
                         "lead_trail_silence_ms": 50},
        "videos": "not generated — locus-equation analysis campaign (video "
                  "playback provided by the Öhman-75 libraries)",
        "created": DATE,
        "full_campaign": {
            "date": DATE, "tool": TOOL[chain],
            "command": ('vtl-synth run "{V1}{C}{V2}" --phonetic --label {id} '
                        "--tvoy 175 --tcons 75 --no-video -o <library>"
                        if chain == "covtl" else
                        "write_seg_file([V1, C, V2], [0.175, 0.075, 0.175]) → "
                        "segment_to_gestural_score → gestural_to_tract → "
                        "tract_to_audio"),
            "items_simulated": len(res), "failures": failures,
        },
    }
    if voy:
        data["vowel_targets"] = voy
        data["stop_targets"] = cons
    data["items"] = []
    for iid in IDS:
        v1, c, v2 = iid.split("_")
        item = {
            "id": iid, "V1": v1, "C": c, "V2": v2,
            "files": {
                "wav": f"wav/{iid}.wav",
                "tract": f"tract/{iid}.tract",
                "spectrogram_sim": f"spectro/{iid}_sim.png",
                "formants": f"formants/{iid}_F123.csv",
            },
            "status": "simulated" if iid in res else "failure",
            "run_date": DATE if iid in res else None,
            "metrics": res.get(iid),
        }
        if chain == "vtl":
            item["files"]["seg"] = f"seg/{iid}.seg"
            item["files"]["ges"] = f"seg/{iid}.ges"
        data["items"].append(item)
    return data

# ------------------------------------------------------------------ index.html
def build_index(chain: str, data: dict) -> None:
    root = LIB[chain]
    css = """body{font-family:Georgia,serif;margin:24px auto;max-width:1150px;color:#22303a}
header h1{color:#17364f;font-size:1.4em} header p{color:#5b6b77}
.filters button{margin:2px 6px;padding:5px 12px;border:1px solid #9db2c4;background:#eef4f9;
border-radius:14px;cursor:pointer} .filters button.active{background:#1f6fb2;color:#fff}
.grid{display:flex;flex-wrap:wrap;gap:10px}
.card{border:1px solid #c9d4dc;border-radius:8px;padding:10px;width:260px;background:#fbfdff}
.card h3{margin:2px 0;color:#17364f}
.meta{font-size:.78em;color:#5b6b77} .status{font-size:.75em;color:#b35c0a}
.mini{width:100%;border:1px solid #c9d4dc;border-radius:4px}
.pending{font-size:.75em;color:#8795a1} audio{width:100%;height:30px;margin-top:6px}"""
    cards = []
    for it in data["items"]:
        iid = it["id"]
        f = it["files"]
        m = it.get("metrics") or {}
        f2 = (f"F2 {m['F2_V1_hz']:.0f} → {m['F2_V2_hz']:.0f} Hz · "
              f"Δ {m['delta_F2_hz']:.0f} Hz" if m else "metrics to be computed")
        audio = (f'<audio controls preload="none" src="{f["wav"]}"></audio>'
                 if (root / f["wav"]).exists()
                 else '<span class="pending">audio not yet generated</span>')
        img = (f'<img class="mini" src="{f["spectrogram_sim"]}" alt="{iid}" '
               f'loading="lazy"/>'
               if (root / f["spectrogram_sim"]).exists()
               else '<div class="pending">spectrogram not yet generated</div>')
        cards.append(
            f'<div class="card" data-c="{it["C"]}">'
            f'<h3>{iid.replace("_", "·")}</h3><p class="meta">{f2}</p>'
            f'<p class="status">{it["status"]}</p>{img}{audio}</div>')
    html = f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">
<title>Extended Öhman Library — 9 vowels ({chain}-pipeline)</title>
<style>{css}</style></head><body>
<header><h1>"Extended Öhman — 9 vowels" library — 243 V1CV2 simulations
({chain}-pipeline)</h1>
<p>Corpus: extension of Öhman (1966), JASA 39(1), 151-168 — 9 SAMPA vowels
a e i o u y E O 2 × 3 plosives × 9 · protocol: Berthommier (2025),
Interspeech (arXiv:2505.22455) · JD3 speaker · V1 175 ms / C 75 ms / V2 175 ms ·
videos not generated (locus-equation analysis campaign).</p>
<div class="filters"><button data-c="*" class="active">all (243)</button>
<button data-c="b">/b/ (81)</button><button data-c="d">/d/ (81)</button>
<button data-c="g">/g/ (81)</button></div></header>
<div class="grid">{''.join(cards)}</div>
<script>document.querySelectorAll('.filters button').forEach(b=>b.onclick=()=>{{
document.querySelectorAll('.filters button').forEach(x=>x.classList.remove('active'));
b.classList.add('active');const c=b.dataset.c;
document.querySelectorAll('.card').forEach(k=>{{
k.style.display=(c==='*'||k.dataset.c===c)?'':'none';}});}});
</script></body></html>"""
    (root / "index.html").write_text(html, encoding="utf-8")

# ------------------------------------------------------------------ post
def post(chain: str, a: int | None = None, b: int | None = None):
    root = LIB[chain]
    staging = STG[chain]
    for d in DIRS:
        (root / d).mkdir(parents=True, exist_ok=True)
    # persistent metrics (incremental resume by slices)
    mpath = root / "metrics_partial.json"
    res = json.loads(mpath.read_text(encoding="utf-8")) if mpath.exists() else {}
    if a is None:
        a, b = 0, 0            # consolidation only
    for iid in IDS[a:b]:
        if iid in res:
            continue
        wav = staging / f"{iid}.wav"
        if not wav.exists():
            continue
        for ext, folder in (("wav", "wav"), ("tract", "tract"),
                            ("seg", "seg"), ("ges", "seg")):
            src = staging / f"{iid}.{ext}"
            if src.exists():
                shutil.copy2(src, root / folder / f"{iid}.{ext}")
        try:
            res[iid] = figure_item(root / "wav" / f"{iid}.wav",
                                   root / "spectro" / f"{iid}_sim.png",
                                   root / "formants" / f"{iid}_F123.csv",
                                   iid, f"{chain}-pipeline")
            mpath.write_text(json.dumps(res, ensure_ascii=False),
                             encoding="utf-8")
        except Exception as exc:
            print(f"{iid}\tPOST FAIL\t{exc}", flush=True)
    failures = [i for i in IDS if i not in res and not (staging / f"{i}.wav").exists()]
    data = build_manifest(chain, res, failures)
    (root / "manifest.json").write_text(
        json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    build_index(chain, data)
    print(f"[{chain}] processed: {len(res)} / {len(IDS)} · failures: {failures}")
    if len(res) == len(IDS):
        mpath.unlink(missing_ok=True)      # final consolidation: cleanup

if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1] not in ("covtl", "vtl"):
        raise SystemExit(__doc__)
    ch = sys.argv[1]
    if len(sys.argv) >= 4:
        post(ch, int(sys.argv[2]), int(sys.argv[3]))
    else:
        post(ch)
