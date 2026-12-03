#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""US-English spectrogram re-render for the EXTENDED library presentation.

Regenerates the 243 per-item spectrogram PNGs of each 9-vowel library with
English axis labels ("time (s)", "frequency (Hz)") and an English title
("spectrogram + F1-F3 (LPC)"), writing them to spectro_en/ so the French
assets in spectro/ remain untouched.  The waveform, LPC formant extraction
and every plotting parameter (figsize, dpi, specgram NFFT/noverlap/cmap,
colors, limits) are identical to the original campaign_postprocess_9v.py
rendering: only the label language changes.

index_en.html is then pointed at spectro_en/ instead of spectro/.
"""
import importlib.util
import sys
import time
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0, "/home/z/my-project/work/covtl-pipeline")
spec = importlib.util.spec_from_file_location(
    "cp9v", "/home/z/my-project/scripts/campaign_postprocess_9v.py")
cp = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cp)          # main-guarded: definitions only

BASE = Path("/home/z/my-project/download/ohman75")
LIBS = {"covtl": BASE / "bibliotheque_ohman9v", "vtl": BASE / "bibliotheque_vtl9v"}
VOY, CONS = "aeiouyEO2", "bdg"
IDS = [f"{v1}_{c}_{v2}" for v1 in VOY for c in CONS for v2 in VOY]


def figure_en(wav_path: Path, png_path: Path, iid: str, chain: str):
    x, fs = cp.lire_wav(wav_path)
    t, F1, F2, F3, rms = cp.formants_lpc(x, fs)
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
    ax.set_title(f"{chain} (JD3):  {v1} {c} {v2}   \u2014   "
                 "spectrogram + F1-F3 (LPC)", fontsize=10.5, fontweight="bold")
    ax.legend(loc="upper right", fontsize=8, ncols=3)
    fig.tight_layout()
    fig.savefig(png_path, bbox_inches="tight")
    plt.close(fig)


def main(only: int | None = None):
    t0 = time.time()
    done = 0
    for ch, root_dir in LIBS.items():
        out_dir = root_dir / "spectro_en"
        out_dir.mkdir(exist_ok=True)
        items = IDS[:only] if only else IDS
        for iid in items:
            wav = root_dir / "wav" / f"{iid}.wav"
            out_png = out_dir / f"{iid}_sim.png"
            if out_png.exists():
                continue            # resumable: already rendered in English
            if not wav.exists():
                print(f"MISSING {wav}", flush=True)
                continue
            figure_en(wav, out_png, iid, f"{ch}-pipeline")

            done += 1
            if done % 25 == 0:
                print(f"  {done} rendered, {time.time()-t0:.0f}s", flush=True)
        # point the English presentation at the English spectrograms
        idx = root_dir / "index_en.html"
        h = idx.read_text(encoding="utf-8")
        h2 = h.replace('src="spectro/', 'src="spectro_en/')
        assert h2.count('spectro_en/') == 243
        if h2 != h:
            idx.write_text(h2, encoding="utf-8")
        print(f"[{ch}] spectro_en done + index_en.html re-pointed", flush=True)
    print(f"TOTAL {done} figures in {time.time()-t0:.0f}s")


if __name__ == "__main__":
    main(only=int(sys.argv[1]) if len(sys.argv) > 1 else None)
