#!/usr/bin/env python3
"""English analysis figures of the Ohman-75 comparison (fig5, fig7).

fig4_comparison_en.png is the original page figure (F2 summary) and is not
regenerated; this script draws the remaining analysis figures from the
delivered data files:

  fig5_f2_s_fits_en.png      - guarded F2 measurements and delivered S-fit
                               summaries on six representative items
  fig7_f2_trajectories_en.png- the 75 F2 trajectories per engine aligned on
                               the occlusion center (silence-masked gaps)

The former five-vowel locus-equation figures (fig6/fig8/fig9) were removed:
the five-vowel locus computation was superseded by the linear locus analysis
of the delivered nine-vowel corpus — see ohman75/locus9v_linear_reproducibility/
(and its retraction note). No figure is drawn from a five-vowel locus fit.

Output: ohman75/figures/
"""

from __future__ import annotations

import json
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import ohman75_library as lib  # noqa: E402

COLOR = {"vtl": "#2563eb", "covtl": "#ea580c"}
LABEL = {"vtl": "VTL-pipeline (VTL 2.3)", "covtl": "COVTL-pipeline (COVTL model)"}
HIGHLIGHT = ("a_b_a", "a_b_i", "a_g_o", "e_d_o", "i_b_u", "u_g_e")

GROUPS4 = ("/b/", "/d/", "[gp]", "[gv]")


def load_json(name):
    with open(os.path.join(lib.DATA_DIR, name), encoding="utf-8") as fh:
        return json.load(fh)


def fig5(fits):
    items = ("a_b_e", "a_d_o", "a_g_i", "e_d_u", "i_b_a", "u_g_e")
    fig, axes = plt.subplots(len(items), 2, figsize=(11.0, 13.5), sharex=False)
    for r, item in enumerate(items):
        for c, side in enumerate(("vtl", "covtl")):
            ax = axes[r][c]
            v1a, v2a = lib.anchors(side, item)
            center = lib.OCCLUSION_CENTER[side]
            w0 = center - lib.DUR_CLOSURE - lib.DUR_V1
            w1 = center + 0.0375 + lib.DUR_V2
            t, cols = lib.load_formants(side, item)
            m = (t >= w0 - 0.02) & (t <= w1 + 0.02) & ~np.isnan(cols["F2"])
            ta1, ta2 = w0 + 0.05, w1 - 0.05
            line = v1a + (v2a - v1a) * (t[m] - ta1) / (ta2 - ta1)
            keep = np.abs(cols["F2"][m] - line) <= lib.CORRIDOR["F2"]
            ax.scatter(t[m][keep] - center, cols["F2"][m][keep] / 1000.0,
                       s=12, color=COLOR[side], label="guarded F2 (LPC)")
            ax.scatter(t[m][~keep] - center, cols["F2"][m][~keep] / 1000.0,
                       s=12, facecolors="none", edgecolors="#9ca3af",
                       label="corridor-rejected")
            ax.axvspan(-lib.DUR_CLOSURE / 2, lib.DUR_CLOSURE / 2,
                       color="#f3f4f6", zorder=0)
            fit = [f for f in fits["fits"]
                   if f["item"] == item and f["side"] == side][0]
            ax.set_title("%s - %s\n%s - R2 %.2f - T10-90 %s" % (
                item.replace("_", " "), LABEL[side].split(" (")[0],
                fit["model"], fit["r2"],
                "%.0f ms" % fit["t10_90_ms"] if fit["t10_90_ms"] else "-"),
                fontsize=9, color=COLOR[side])
            if r == len(items) - 1:
                ax.set_xlabel("time from occlusion center (s)", fontsize=9)
            if c == 0:
                ax.set_ylabel("F2 (kHz)", fontsize=9)
            ax.grid(alpha=0.25)
            if r == 0 and c == 0:
                ax.legend(fontsize=7, loc="upper left")
    fig.suptitle("F2 S-curve fits - corridor-guarded, silence-masked LPC "
                 "measurements (six representative items of the 75)",
                 fontsize=12)
    fig.tight_layout(rect=(0, 0, 1, 0.975))
    out = os.path.join(lib.FIGURES_DIR, "fig5_f2_s_fits_en.png")
    fig.savefig(out, dpi=150)
    plt.close(fig)
    return out


def fig7():
    fig, axes = plt.subplots(1, 2, figsize=(12.5, 6.0), sharey=True)
    for c, side in enumerate(("vtl", "covtl")):
        ax = axes[c]
        center = lib.OCCLUSION_CENTER[side]
        for item in lib.items():
            t, cols = lib.load_formants(side, item)
            tt = t - center
            yy = cols["F2"] / 1000.0
            hl = item in HIGHLIGHT
            ax.plot(tt, yy, linewidth=1.6 if hl else 0.5,
                    alpha=1.0 if hl else 0.25,
                    color=COLOR[side] if hl else "#9ca3af")
        ax.axvspan(-lib.DUR_CLOSURE / 2, lib.DUR_CLOSURE / 2,
                   color="#f3f4f6", zorder=0)
        ax.set_xlim(-0.32, 0.32)
        ax.set_xlabel("time from occlusion center (s)", fontsize=9)
        ax.set_title(LABEL[side], fontsize=10, color=COLOR[side])
        ax.grid(alpha=0.25)
    axes[0].set_ylabel("F2 (kHz)", fontsize=9)
    fig.suptitle("The 75 F2 trajectories in S - silence-masked gaps, aligned "
                 "on the occlusion center (75 ms window shaded); six items "
                 "highlighted", fontsize=12)
    fig.tight_layout(rect=(0, 0, 1, 0.94))
    out = os.path.join(lib.FIGURES_DIR, "fig7_f2_trajectories_en.png")
    fig.savefig(out, dpi=150)
    plt.close(fig)
    return out


def main() -> int:
    os.makedirs(lib.FIGURES_DIR, exist_ok=True)
    fits = load_json("f2_s_fits_2x75.json")
    for fn, out in ((fig5, "fig5_f2_s_fits_en.png"),
                    (fig7, "fig7_f2_trajectories_en.png")):
        path = fn(fits) if fn is fig5 else fn()
        print("wrote %s" % path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
