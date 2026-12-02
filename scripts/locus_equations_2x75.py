#!/usr/bin/env python3
"""Locus equations of the 2x75 Ohman VCV items (F2 and F3, both engines).

Implements the prescription of Berthommier (2025), Interspeech,
arXiv:2505.22455, as applied in the project analysis note:

  * regression F2c(dt) = a * F2v + b over the 25 items of each consonant
    group, at the prescribed points dt = -40, 0, +40 ms around the
    occlusion center (the VC mirror dt = -40 ms is added: Ohman measured
    both sides);
  * /g/ is split into its palatal [gp] (anchor vowel in {i, e}) and velar
    [gv] variants, and is also regressed pooled;
  * the occlusion-center point (dt = 0) is not observable: it is linearly
    interpolated between the two measured neighbors;
  * LPC artifact guards: measurement band around the side anchor and
    corridor spanning the two vowel anchors (see ohman75_library).

Outputs (ohman75/data/):
  locus_equations_2x75.json        - the 60 regressions (30 F2 + 30 F3)
  locus_equations_2x75.csv         - the same, one row per regression
  locus_equations_2x75_points.csv  - the (F2v, F2c) points of each cell

The delivered F2 regressions reproduce the validated values of the project
analysis note (Table 1) on the key cells - e.g. vtl /b/ dt = -40 ms:
slope 0.45, R2 0.98, locus 1083 Hz, n 21; [gv] at dt = +40 ms crosses the
unit slope (velar locus no longer defined). Run with --check to print the
comparison against the note.
"""

from __future__ import annotations

import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import ohman75_library as lib  # noqa: E402

GROUPS = ("/b/", "/d/", "[gp]", "[gv]", "/g/ pooled")

# Reference values of the project analysis note (Table 1, F2):
# (group, dt_ms, side) -> (slope, se, r2, locus_hz, n)
NOTE_TABLE1 = {
    ("/b/", -40, "covtl"): (0.83, 0.13, 0.79, 437, 12),
    ("/b/", -40, "vtl"): (0.45, 0.02, 0.98, 1083, 21),
    ("/b/", 0, "covtl"): (0.48, 0.13, 0.58, 1543, 12),
    ("/b/", 0, "vtl"): (0.19, 0.05, 0.39, 1163, 21),
    ("/b/", 40, "covtl"): (0.78, 0.08, 0.83, 1608, 24),
    ("/b/", 40, "vtl"): (0.60, 0.06, 0.83, 1212, 25),
    ("/d/", -40, "covtl"): (0.61, 0.08, 0.82, 2074, 15),
    ("/d/", -40, "vtl"): (0.40, 0.03, 0.93, 1813, 21),
    ("/d/", 0, "covtl"): (0.41, 0.10, 0.58, 1669, 15),
    ("/d/", 0, "vtl"): (0.25, 0.06, 0.55, 1779, 18),
    ("/d/", 40, "covtl"): (0.80, 0.03, 0.97, 1891, 25),
    ("/d/", 40, "vtl"): (0.56, 0.03, 0.96, 1963, 18),
    ("[gp]", 40, "vtl"): (2.36, 0.37, 0.83, 2103, 10),
    ("[gv]", -40, "covtl"): (1.44, 0.22, 0.78, 824, 14),
    ("[gv]", -40, "vtl"): (0.78, 0.24, 0.47, 1866, 14),
    ("[gv]", 0, "covtl"): (0.66, 0.29, 0.34, 1183, 12),
    ("[gv]", 0, "vtl"): (0.53, 0.38, 0.14, 1803, 14),
    ("[gv]", 40, "covtl"): (1.13, 0.05, 0.97, 772, 15),
    ("/g/ pooled", -40, "covtl"): (0.74, 0.13, 0.66, 1093, 18),
    ("/g/ pooled", -40, "vtl"): (0.84, 0.04, 0.94, 2253, 24),
}

PROTOCOL = {
    "prescription": "Berthommier (2025), Interspeech, arXiv:2505.22455",
    "regression": "F2c(dt) = a * F2v + b ; locus F2L = b / (1 - a)",
    "measure_points_ms": list(lib.LE_DT_MS),
    "frame_tolerance_ms": lib.LE_TOL_S * 1000.0,
    "dt0": "linear interpolation between the dt = -40/+40 ms neighbors "
           "(the occlusion-center F2 is not observable)",
    "grouping": "[gp] if the anchor vowel of the measured side is in {i, e}, "
                "else [gv]; '/g/ pooled' as control; dt<=0 anchors on V1, "
                "dt>0 anchors on V2",
    "occlusion_center_s": lib.OCCLUSION_CENTER,
    "guards": {
        "band_hz": lib.BAND,
        "corridor_hz": lib.CORRIDOR,
        "corridor_definition": "min(anchors) - corridor <= measure "
                               "<= max(anchors) + corridor",
    },
    "anchors": "manifest metrics: median F2/F3 over the stable windows of "
               "the V1/V2 plateaus",
}


def build_side(side: str, formant: str = "F2") -> dict:
    """All regressions of one side and one formant + the underlying points."""
    points_by_cell = {}
    for item in lib.items():
        pts = lib.le_measure_points(side, item, formant)
        for dt_ms, pt in pts.items():
            if pt is None:
                continue
            g = lib.consonant_group(item, dt_ms)
            for grp in ({g, "/g/ pooled"} if item[2] == "g" else {g}):
                points_by_cell.setdefault((grp, dt_ms), []).append(
                    (item, pt["F2v"], pt["F2c"]))
    cells = {}
    for (grp, dt_ms), pts in points_by_cell.items():
        reg = lib.regress([(fv, fc) for _, fv, fc in pts])
        if reg is not None:
            reg = dict(reg)
            reg["slope"] = reg["a"]
            reg["intercept_hz"] = reg["b"]
            reg["items"] = sorted(it for it, _, _ in pts)
            cells["%s@%+d" % (grp, dt_ms)] = reg
    # every (group, dt) cell exists in the deliverable; cells with fewer
    # than 3 valid points are reported as not estimable
    for grp in GROUPS:
        for dt_ms in lib.LE_DT_MS:
            cells.setdefault("%s@%+d" % (grp, dt_ms), None)
    return cells, points_by_cell


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--check", action="store_true",
                    help="compare the F2 regressions against the analysis "
                         "note Table 1 and print the result")
    args = ap.parse_args()

    all_cells, all_points = {}, {}
    for side in ("vtl", "covtl"):
        for formant in ("F2", "F3"):
            cells, pts = build_side(side, formant)
            all_cells[(side, formant)] = cells
            all_points[(side, formant)] = pts

    # ----- JSON -----
    payload = {
        "description": "Locus equations of the 2x75 Ohman (1966) VCV items "
                       "- covtl-pipeline vs vtl-pipeline (150 items)",
        "protocol": PROTOCOL,
        "regressions": [],
    }
    for side in ("vtl", "covtl"):
        for formant in ("F2", "F3"):
            for key in sorted(all_cells[(side, formant)],
                              key=lambda k: (k.split("@")[0], int(k.split("@")[1]))):
                reg = all_cells[(side, formant)][key]
                grp, dt = key.split("@")
                row = {
                    "side": side, "engine": "covtl-pipeline" if side == "covtl"
                    else "vtl-pipeline",
                    "formant": formant, "group": grp, "dt_ms": int(dt),
                    "n": reg["n"] if reg else 0,
                    "estimable": reg is not None,
                    "slope_a": round(reg["a"], 3) if reg else None,
                    "slope_se": round(reg["se"], 3) if reg and reg["se"] == reg["se"] else None,
                    "intercept_b_hz": round(reg["b"], 1) if reg else None,
                    "r2": round(reg["r2"], 3) if reg else None,
                    "locus_hz": round(reg["locus_hz"], 1) if reg and reg["locus_hz"] else None,
                    "locus_defined": bool(reg and reg["locus_hz"] is not None),
                    "items": reg["items"] if reg else [],
                }
                payload["regressions"].append(row)
    json_path = os.path.join(lib.DATA_DIR, "locus_equations_2x75.json")
    lib.write_json(json_path, payload)

    # ----- CSV -----
    csv_path = os.path.join(lib.DATA_DIR, "locus_equations_2x75.csv")
    lib.write_csv(csv_path,
                  ["side", "engine", "formant", "group", "dt_ms", "n",
                   "estimable", "slope_a", "slope_se", "intercept_b_hz",
                   "r2", "locus_hz", "locus_defined"],
                  [[r["side"], r["engine"], r["formant"], r["group"],
                    r["dt_ms"], r["n"], r["estimable"],
                    "" if r["slope_a"] is None else r["slope_a"],
                    "" if r["slope_se"] is None else r["slope_se"],
                    "" if r["intercept_b_hz"] is None else r["intercept_b_hz"],
                    "" if r["r2"] is None else r["r2"],
                    "" if r["locus_hz"] is None else r["locus_hz"],
                    r["locus_defined"]] for r in payload["regressions"]])

    # ----- points CSV -----
    pts_path = os.path.join(lib.DATA_DIR, "locus_equations_2x75_points.csv")
    rows = []
    for (side, formant), cells in sorted(all_points.items()):
        for (grp, dt_ms), pts in sorted(cells.items()):
            for item, fv, fc in pts:
                rows.append([side, formant, grp, dt_ms, item,
                             round(fv, 1), round(fc, 1)])
    lib.write_csv(pts_path,
                  ["side", "formant", "group", "dt_ms", "item",
                   "Fv_hz", "Fc_hz"], rows)

    print("wrote %s (%d regressions)" % (json_path, len(payload["regressions"])))
    print("wrote %s" % csv_path)
    print("wrote %s (%d points)" % (pts_path, len(rows)))

    # ----- validation against the analysis note -----
    if args.check:
        print("\nValidation against the project analysis note (Table 1, F2):")
        nok = 0
        for (grp, dt, side), ref in sorted(NOTE_TABLE1.items()):
            got = all_cells[(side, "F2")].get("%s@%+d" % (grp, dt))
            if got is None:
                print("  %-6s %+4d %-12s not estimable (note: a=%.2f n=%d)"
                      % (side, dt, grp, ref[0], ref[4]))
                continue
            match = (abs(got["a"] - ref[0]) <= 0.05 and
                     abs(got["r2"] - ref[2]) <= 0.05)
            nok += match
            print("  %-6s %+4d %-12s a=%5.2f (note %5.2f)  R2=%5.2f (%5.2f)  "
                  "F2L=%6s (%5d)  n=%2d (%2d)  %s"
                  % (side, dt, grp, got["a"], ref[0], got["r2"], ref[2],
                     "%.0f" % got["locus_hz"] if got["locus_hz"] else "undef",
                     ref[3], got["n"], ref[4],
                     "MATCH" if match else "differs"))
        print("%d/%d cells within tolerance (slope 0.05, R2 0.05)"
              % (nok, len(NOTE_TABLE1)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
