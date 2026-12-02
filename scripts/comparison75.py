#!/usr/bin/env python3
"""Per-item metrics of the Ohman-75 mirror comparison -> comparison75.json.

Joins the two delivery manifests (vtl75_library, ohman75_library)
item by item and attaches the delivered F2 S-fit summaries, giving the
complete per-item record shown by the coupled page:

  * identical inputs and requested gesture durations
    (V1 175 ms / closure 75 ms / V2 175 ms, 50 ms silences);
  * per-side audio duration and the constant COVTL/VTL ratio (engine
    margins, identical gestures);
  * per-side formant anchors (F1/F2/F3 at V1 and V2, medians over the
    stable plateau windows), F2 min/max and the Delta-F2 excursion
    (F2max - F2min);
  * the delivered F2 S-fit summary of each side (model, R2, T10-90).

Output: ohman75/data/comparison75.json
"""

from __future__ import annotations

import os
import sys
import wave

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import ohman75_library as lib  # noqa: E402

PAGE = os.path.join(lib.OHMAN75, "comparison75_en_embedded.html")

FORMANTS = ("F1", "F2", "F3")


def wav_duration_s(side: str, item: str) -> float:
    """True audio duration from the WAV header (the manifests store a
    2-decimal rounding of it)."""
    path = os.path.join(lib.SIDE_DIRS[side], "wav", item + ".wav")
    with wave.open(path, "rb") as w:
        return w.getnframes() / float(w.getframerate())


def main() -> int:
    import argparse

    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--page", default=PAGE)
    args = ap.parse_args()

    vtl = lib.manifest_items("vtl")
    covtl = lib.manifest_items("covtl")
    fits = lib.parse_fit_summaries(args.page)

    items_out = []
    for item in lib.items():
        mv, mc = vtl[item]["metrics"], covtl[item]["metrics"]
        dv, dc = wav_duration_s("vtl", item), wav_duration_s("covtl", item)
        fv1, fv2 = mv["F2_V1_hz"], mv["F2_V2_hz"]
        fc1, fc2 = mc["F2_V1_hz"], mc["F2_V2_hz"]
        formants = {}
        for side, met in (("vtl", mv), ("covtl", mc)):
            rec = {}
            for f in FORMANTS:
                rec[f + "_V1_hz"] = met[f + "_V1_hz"]
                rec[f + "_V2_hz"] = met[f + "_V2_hz"]
            rec["F2_min_hz"] = met["F2_min_hz"]
            rec["F2_max_hz"] = met["F2_max_hz"]
            rec["delta_F2_hz"] = met["delta_F2_hz"]
            formants[side] = rec
        items_out.append({
            "id": item,
            "V1": item[0], "C": item[2], "V2": item[4],
            "polar_targets": {
                "V1": lib.VOWEL_TARGETS[item[0]],
                "C": lib.STOP_TARGETS[item[2]],
                "V2": lib.VOWEL_TARGETS[item[4]],
            },
            "duration_s": {
                "vtl": dv,
                "covtl": dc,
                "gap_ms": round((dc - dv) * 1000.0),
                "ratio_covtl_over_vtl": round(dc / dv, 2),
            },
            "requested_durations_ms": {
                "V1": lib.DUR_V1 * 1000.0, "closure": lib.DUR_CLOSURE * 1000.0,
                "V2": lib.DUR_V2 * 1000.0, "silences": lib.DUR_SIL * 1000.0,
            },
            "formants": formants,
            "f2_s_fit": {
                "vtl": fits[item]["vtl"],
                "covtl": fits[item]["covtl"],
            },
        })

    n = len(items_out)
    tot_vtl = sum(it["duration_s"]["vtl"] for it in items_out)
    tot_covtl = sum(it["duration_s"]["covtl"] for it in items_out)
    payload = {
        "description": "Ohman-75 mirror comparison - per-item metrics of the "
                       "75 VCV logatomes of Ohman (1966), JASA 39(1), 151-168, "
                       "synthesized by covtl-pipeline (COVTL polar model) and "
                       "vtl-pipeline (VocalTractLab 2.3 chain) with the same "
                       "JD3 speaker and identical requested gesture durations",
        "protocol": {
            "inputs": "identical SAMPA logatomes {V1}{C}{V2}",
            "requested_durations_ms": {"V1": 175.0, "closure": 75.0,
                                       "V2": 175.0, "silences": 50.0},
            "speaker": "JD3 (VocalTractLab), identical on both sides "
                       "(SHA-256 e1e592da...8a503)",
            "engines": {
                "vtl": "vtl-pipeline 0.1.0: .seg -> .ges -> .tract -> "
                       ".wav (VocalTractLab 2.3)",
                "covtl": "covtl-pipeline: COVTL polar targets (rho, theta) "
                         "-> vtl-synth 1.2.4 / covtl 1.2.6 (VTL 2.4)",
            },
            "occlusion_center_s": lib.OCCLUSION_CENTER,
            "formant_extraction": "LPC on a 16 kHz resampling, 25 ms window, "
                                  "10 ms step, order 16; unstable F2 traces "
                                  "during silent periods are removed",
            "vowel_targets_polar": lib.VOWEL_TARGETS,
            "stop_targets_polar": lib.STOP_TARGETS,
        },
        "campaign_summary": {
            "items": n,
            "total_audio_s": {"vtl": round(tot_vtl, 1),
                              "covtl": round(tot_covtl, 1)},
            "ratio_covtl_over_vtl": round(tot_covtl / tot_vtl, 2),
            "mean_duration_gap_ms": round(
                sum(it["duration_s"]["gap_ms"] for it in items_out) / n),
            "mean_delta_F2_hz": {
                "vtl": round(sum(it["formants"]["vtl"]["delta_F2_hz"]
                                 for it in items_out) / n),
                "covtl": round(sum(it["formants"]["covtl"]["delta_F2_hz"]
                                   for it in items_out) / n),
            },
        },
        "items": items_out,
    }
    out = os.path.join(lib.DATA_DIR, "comparison75.json")
    lib.write_json(out, payload)
    s = payload["campaign_summary"]
    print("wrote %s (%d items)" % (out, n))
    print("campaign summary:", s)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
