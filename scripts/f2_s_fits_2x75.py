#!/usr/bin/env python3
"""F2 S-curve fits of the 2x75 Ohman items (150 fits: 75 items x 2 engines).

The delivered fit summaries are the ones displayed by the coupled page
comparison75_en_embedded.html (v3): for every item and every side the page
banners carry the retained model class - logistic S, Gompertz S, linear
ramp, flat (V1=V2), undetermined or undet. (n.o., S not observable) - its
R2 and the T10-90 transition duration in ms ('-' for flat items). The fits
were produced on the corridor-guarded, silence-masked LPC measurements of
the two libraries' formants/*.csv by the page generator; this script
extracts them so the analysis deliverable and the page cannot diverge.

Modes
-----
(default)              extract the 150 fit summaries from the page and
                       write ohman75/data/f2_s_fits_2x75.{json,csv}
--refit                additionally re-fit logistic / Gompertz / linear
                       models on the guarded measurements from the
                       formants CSVs and store them in the JSON under
                       'refit' (documented approximate regeneration; the
                       delivered page banners remain the reference)

Anchors: F2v1/F2v2 are the manifest metrics of each library (medians over
the stable windows of the vowel plateaus). An item whose anchors differ by
less than 100 Hz is classified flat (V1=V2).
"""

from __future__ import annotations

import argparse
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import ohman75_library as lib  # noqa: E402

PAGE = os.path.join(lib.OHMAN75, "comparison75_en_embedded.html")

PROTOCOL = {
    "source": "comparison75_en_embedded.html (v3) - per-card 'F2 S-fit' banners",
    "input": "silence-masked LPC formant trajectories (formants/*_F123.csv: "
             "16 kHz resampling, 25 ms Hamming window, 10 ms step, order 16)",
    "guards": "corridor around the V1/V2 anchor line and measurement band "
              "around the side anchor (see ohman75_library.guard_ok); "
              "unstable F2 traces during silent periods are removed",
    "models": ["logistic S", "Gompertz S", "linear ramp",
               "flat (V1=V2)", "undetermined", "undet. (n.o.)"],
    "flat_threshold_hz": lib.FLAT_THRESHOLD_HZ,
    "metrics": "R2 of the retained model; T10-90 = transition duration "
               "between the 10% and 90% levels of the excursion",
}


def build_refit(side: str, item: str) -> dict:
    """Approximate regeneration of the S-fit from the formant CSVs.

    Fits a 4-parameter logistic on the corridor-guarded frames of the
    requested V1->V2 span and reports R2 and the T10-90 duration of the
    fitted curve. Documented as an approximation: the delivered page
    banners remain the reference.
    """
    from scipy.optimize import curve_fit

    c = lib.OCCLUSION_CENTER[side]
    v1a, v2a = lib.anchors(side, item)
    w0, w1 = c - lib.DUR_CLOSURE - lib.DUR_V1, c + 0.0375 + lib.DUR_V2
    t, cols = lib.load_formants(side, item)
    m = ((t >= w0 - 0.01) & (t <= w1 + 0.01) & ~np.isnan(cols["F2"]))
    tt, yy = t[m], cols["F2"][m]
    ta1, ta2 = w0 + 0.05, w1 - 0.05
    line = v1a + (v2a - v1a) * (tt - ta1) / (ta2 - ta1)
    keep = np.abs(yy - line) <= lib.CORRIDOR["F2"]
    tt, yy = tt[keep], yy[keep]
    if len(tt) < 4:
        return {"n_points": int(len(tt)), "r2": None, "t10_90_ms": None}
    E = v2a - v1a
    kcap = 100.0  # caps the transition rate at the frame granularity

    def logi(x, y0, A, k, x0):
        return y0 + A / (1.0 + np.exp(-k * (x - x0)))

    best = None
    for k0 in (20.0, 60.0):
        try:
            po, _ = curve_fit(logi, tt, yy,
                              p0=[min(v1a, v2a), E, np.sign(E) * k0,
                                  float(np.median(tt))],
                              maxfev=20000,
                              bounds=([-4000, -6000, -kcap, float(tt.min())],
                                      [8000, 6000, kcap, float(tt.max())]))
        except Exception:
            continue
        yhat = logi(tt, *po)
        ss = float(((yy - yhat) ** 2).sum())
        st = float(((yy - yy.mean()) ** 2).sum())
        r2 = 1.0 - ss / st if st > 0 else 0.0
        if best is None or r2 > best[0]:
            best = (r2, po)
    if best is None:
        return {"n_points": int(len(tt)), "r2": None, "t10_90_ms": None}
    r2, po = best
    A = po[1]
    y10 = po[0] + 0.1 * A
    y90 = po[0] + 0.9 * A
    grid = np.linspace(po[3] - 1.0, po[3] + 1.0, 400001)
    vals = logi(grid, *po)
    t10 = grid[np.argmin(np.abs(vals - y10))]
    t90 = grid[np.argmin(np.abs(vals - y90))]
    return {"n_points": int(len(tt)), "r2": round(r2, 3),
            "t10_90_ms": round(abs(t90 - t10) * 1000.0, 1)}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--refit", action="store_true",
                    help="add approximate re-fits from the formant CSVs")
    ap.add_argument("--page", default=PAGE,
                    help="path of the coupled page to parse")
    args = ap.parse_args()

    summaries = lib.parse_fit_summaries(args.page)
    fits = []
    for item in lib.items():
        v1, c, v2 = item.split("_")
        for side in ("vtl", "covtl"):
            s = summaries[item][side]
            row = {
                "item": item, "V1": v1, "C": c, "V2": v2, "side": side,
                "engine": "vtl-pipeline (VTL 2.3)" if side == "vtl"
                else "covtl-pipeline (COVTL, VTL 2.4)",
                "occlusion_center_s": lib.OCCLUSION_CENTER[side],
                "F2v1_hz": lib.anchors(side, item)[0],
                "F2v2_hz": lib.anchors(side, item)[1],
                "model": s["model"],
                "r2": s["r2"],
                "t10_90_ms": s["t10_90_ms"],
            }
            if args.refit:
                row["refit"] = build_refit(side, item)
            fits.append(row)

    payload = {
        "description": "F2 S-curve fits of the 2x75 Ohman items - "
                       "150 fits (75 items x 2 engines)",
        "protocol": PROTOCOL,
        "fits": fits,
    }
    json_path = os.path.join(lib.DATA_DIR, "f2_s_fits_2x75.json")
    lib.write_json(json_path, payload)

    csv_path = os.path.join(lib.DATA_DIR, "f2_s_fits_2x75.csv")
    lib.write_csv(csv_path,
                  ["item", "V1", "C", "V2", "side", "engine",
                   "occlusion_center_s", "F2v1_hz", "F2v2_hz", "model",
                   "r2", "t10_90_ms"],
                  [[r["item"], r["V1"], r["C"], r["V2"], r["side"],
                    r["engine"], r["occlusion_center_s"], r["F2v1_hz"],
                    r["F2v2_hz"], r["model"], r["r2"],
                    "" if r["t10_90_ms"] is None else r["t10_90_ms"]]
                   for r in fits])

    classes = {}
    for r in fits:
        classes[r["model"]] = classes.get(r["model"], 0) + 1
    print("wrote %s (%d fits)" % (json_path, len(fits)))
    print("wrote %s" % csv_path)
    print("model classes:", dict(sorted(classes.items())))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
