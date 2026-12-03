#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""US-English spectrogram re-render for the FIRST-PASS Ohman-75 libraries.

Regenerates the 75 per-item spectrogram PNGs of each 5-vowel first-pass
library (ohman75_library = covtl chain, vtl75_library = VTL chain) with
English axis labels ("time (s)", "frequency (Hz)") and an English title
("spectrogram + F1-F3 (LPC)"), writing them directly into each library's
spectro/ folder (the folder the comparison pages point to). The waveform,
LPC formant extraction and every plotting parameter (figsize, dpi, specgram
NFFT/noverlap/cmap, colors, limits) are identical to the original first-pass
rendering: only the label language changes. 150 figures total (2 x 75).

Usage: python -E render_spectro_en_75.py   (resumable: existing PNGs skipped)
"""
import importlib.util
import time
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

spec = importlib.util.spec_from_file_location(
    "cp75", Path(__file__).resolve().parent / "campaign_postprocess_9v.py")
cp = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cp)          # main-guarded: definitions only

BASE = Path(__file__).resolve().parents[2]     # repository ohman75/
LIBS = {
    "covtl": (BASE / "ohman75_library", "Simulation covtl (JD3)"),
    "vtl": (BASE / "vtl75_library", "vtl-pipeline (VTL 2.3, JD3)"),
}
VOY, CONS = "aeiou", "bdg"
IDS = [f"{v1}_{c}_{v2}" for v1 in VOY for c in CONS for v2 in VOY]


def figure_en(wav_path: Path, png_path: Path, iid: str, titre: str):
    x, fs = cp.read_wav(wav_path)
    t, F1, F2, F3, rms = cp.lpc_formants(x, fs)
    mask = ~np.isnan(F2)
    fig, ax = plt.subplots(figsize=(7.0, 3.8), dpi=300)
    ax.specgram(x, NFFT=1024, Fs=fs, noverlap=896, cmap="gray_r",
                xextent=(0, len(x) / fs), vmin=-140)
    for F, c, lb in ((F1, "#1f6fb2", "F1"), (F2, "#c0392b", "F2"),
                     (F3, "#2ca25f", "F3")):
        ax.plot(t[mask], F[mask], color=c, lw=1.8, label=lb)
    ax.set_xlim(0, len(x) / fs)
    ax.set_ylim(0, 4000)
    ax.set_xlabel("time (s)")
    ax.set_ylabel("frequency (Hz)")
    v1, c, v2 = iid.split("_")
    ax.set_title(f"{titre}:  {v1} {c} {v2}   \u2014   "
                 "spectrogram + F1-F3 (LPC)", fontsize=10.5, fontweight="bold")
    ax.legend(loc="upper right", fontsize=8, ncols=3)
    fig.tight_layout()
    fig.savefig(png_path, bbox_inches="tight")
    plt.close(fig)


def main():
    t0 = time.time()
    done = 0
    for ch, (racine, titre) in LIBS.items():
        out_dir = racine / "spectro"
        out_dir.mkdir(exist_ok=True)
        for iid in IDS:
            wav = racine / "wav" / f"{iid}.wav"
            out_png = out_dir / f"{iid}_sim.png"
            if out_png.exists() and "--force" not in sys.argv:
                continue            # resumable: already rendered in English
            if not wav.exists():
                print(f"MISSING {wav}", flush=True)
                continue
            figure_en(wav, out_png, iid, titre)
            done += 1
            if done % 25 == 0:
                print(f"  {done} rendered, {time.time()-t0:.0f}s", flush=True)
        n = len(list(out_dir.glob('*.png')))
        print(f"[{ch}] spectro done: {n}/75 in {time.time()-t0:.0f}s", flush=True)
    print(f"TOTAL {done} figures in {time.time()-t0:.0f}s")


if __name__ == "__main__":
    import sys
    main()
