#!/usr/bin/env python3
"""English analysis figures of the Ohman-75 comparison (fig5 - fig9).

fig4_comparison_en.png is the original page figure (F2 summary) and is not
regenerated; this script draws the remaining analysis figures from the
delivered data files:

  fig5_f2_s_fits_en.png      - guarded F2 measurements and delivered S-fit
                               summaries on six representative items
  fig6_locus_F2_en.png       - locus equations F2v-F2c at dt = -40/0/+40 ms,
                               both engines, with the F2L = b/(1-a) loci
  fig7_f2_trajectories_en.png- the 75 F2 trajectories per engine aligned on
                               the occlusion center (silence-masked gaps)
  fig8_locus_F3_en.png       - locus equations of F3 at dt = +/-40 ms
  fig9_locus_F2L_en.png      - locus frequencies F2L per occlusive, engine
                               and measure point (alveolar reference line)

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


def _le_axes(cells, formant):
    """3 measure points x 2 engines scatter panels with regressions."""
    fig, axes = plt.subplots(2, 3, figsize=(12.5, 8.2))
    for r, side in enumerate(("vtl", "covtl")):
        for c, dt in enumerate((-40, 0, 40)):
            ax = axes[r][c]
            for grp, marker in zip(GROUPS4, ("o", "s", "^", "D")):
                pts = [p for p in cells["points"]
                       if p["side"] == side and p["formant"] == formant
                       and p["group"] == grp and int(p["dt_ms"]) == dt]
                if not pts:
                    continue
                xs = [p["Fv_hz"] for p in pts]
                ys = [p["Fc_hz"] for p in pts]
                ax.scatter(xs, ys, s=16, marker=marker, alpha=0.75,
                           color=COLOR[side], label=grp)
            reg = [g for g in cells["regressions"]
                   if g["side"] == side and g["formant"] == formant
                   and int(g["dt_ms"]) == dt and g["estimable"]]
            for g in reg:
                a, b = g["slope_a"], g["intercept_b_hz"]
                x0, x1 = 500.0, 3000.0
                ax.plot([x0, x1], [a * x0 + b, a * x1 + b], "-",
                        color=COLOR[side], alpha=0.7, linewidth=1.4)
                txt = "a=%.2f R2=%.2f" % (a, g["r2"])
                if g["locus_hz"]:
                    ax.scatter([x0], [x0], marker="D", s=0)  # keep legend off
                    ax.annotate(txt + " - F2L=%d Hz" % round(g["locus_hz"]),
                                xy=(0.03, 0.93 - 0.09 * reg.index(g)),
                                xycoords="axes fraction", fontsize=7,
                                color=COLOR[side])
                else:
                    ax.annotate(txt + " - locus undefined (slope > 1)",
                                xy=(0.03, 0.93 - 0.09 * reg.index(g)),
                                xycoords="axes fraction", fontsize=7,
                                color=COLOR[side])
            ax.plot([400, 3200], [400, 3200], "--", color="#9ca3af",
                    linewidth=0.9)
            ax.set_xlim(400, 3200)
            ax.set_ylim(300, 3600)
            ax.set_xlabel("F2v (Hz) - stable-vowel anchor", fontsize=8)
            if c == 0:
                ax.set_ylabel("%s\nF2c (Hz)" % LABEL[side], fontsize=8)
            ax.set_title("dt = %+d ms" % dt, fontsize=9)
            ax.grid(alpha=0.25)
            ax.set_aspect("equal")
    handles, labels_ = axes[0][0].get_legend_handles_labels()
    fig.legend(handles, labels_, loc="lower center", ncol=4, fontsize=8)
    fig.suptitle("Locus equations of F2 after Berthommier (2025) - "
                 "F2c(dt) = a x F2v + b, diamonds give F2L = b/(1-a)",
                 fontsize=12)
    fig.tight_layout(rect=(0, 0.05, 1, 0.96))
    return fig


def fig6(le):
    fig = _le_axes(le, "F2")
    out = os.path.join(lib.FIGURES_DIR, "fig6_locus_F2_en.png")
    fig.savefig(out, dpi=150)
    plt.close(fig)
    return out


def fig8(le):
    fig = _le_axes(le, "F3")
    fig.suptitle("Locus equations of F3 at the prescribed measure points - "
                 "weakly structured (LPC noise at the closure dominates)",
                 fontsize=12)
    out = os.path.join(lib.FIGURES_DIR, "fig8_locus_F3_en.png")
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


def fig9(le):
    fig, axes = plt.subplots(1, 3, figsize=(12.5, 4.6), sharey=True)
    width = 0.35
    for c, dt in enumerate((-40, 0, 40)):
        ax = axes[c]
        for i, side in enumerate(("vtl", "covtl")):
            xs, ys, offs = [], [], []
            for j, grp in enumerate(GROUPS4 + ("/g/ pooled",)):
                reg = [g for g in le["regressions"]
                       if g["side"] == side and g["formant"] == "F2"
                       and g["group"] == grp and int(g["dt_ms"]) == dt
                       and g["estimable"] and g["locus_hz"]]
                if reg and abs(reg[0]["slope_a"]) < 1.0:
                    xs.append(j + (i - 0.5) * width)
                    ys.append(reg[0]["locus_hz"])
            ax.bar(xs, ys, width=width, color=COLOR[side],
                   label=LABEL[side].split(" (")[0])
        ax.axhline(1700, color="#6b7280", linestyle=":", linewidth=1.2)
        ax.set_xticks(range(len(GROUPS4) + 1))
        ax.set_xticklabels(GROUPS4 + ("/g/",), fontsize=8)
        ax.set_title("dt = %+d ms" % dt, fontsize=9)
        ax.grid(alpha=0.25, axis="y")
        if c == 0:
            ax.set_ylabel("locus frequency F2L (Hz)", fontsize=9)
    axes[0].legend(fontsize=8)
    axes[1].annotate("alveolar locus ~ 1700 Hz (Ohman 1966)",
                     xy=(0.02, 1720), fontsize=8, color="#374151")
    fig.suptitle("Locus frequencies F2L = b/(1-a) per occlusive, engine and "
                 "measure point (bars omitted where the slope is not defined)",
                 fontsize=11)
    fig.tight_layout(rect=(0, 0, 1, 0.92))
    out = os.path.join(lib.FIGURES_DIR, "fig9_locus_F2L_en.png")
    fig.savefig(out, dpi=150)
    plt.close(fig)
    return out


def main() -> int:
    os.makedirs(lib.FIGURES_DIR, exist_ok=True)
    fits = load_json("f2_s_fits_2x75.json")
    le = load_json("locus_equations_2x75.json")
    points = []
    with open(os.path.join(lib.DATA_DIR, "locus_equations_2x75_points.csv"),
              encoding="utf-8") as fh:
        import csv
        points = list(csv.DictReader(fh))
    le_all = {"regressions": le["regressions"], "points": points}
    for fn, out in ((fig5, "fig5_f2_s_fits_en.png"),
                    (lambda _: fig6(le_all), "fig6_locus_F2_en.png"),
                    (lambda _: fig7(), "fig7_f2_trajectories_en.png"),
                    (lambda _: fig8(le_all), "fig8_locus_F3_en.png"),
                    (lambda _: fig9(le_all), "fig9_locus_F2L_en.png")):
        path = fn(fits)
        print("wrote %s" % path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
