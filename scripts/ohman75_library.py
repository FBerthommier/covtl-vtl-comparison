#!/usr/bin/env python3
"""Shared library for the Ohman-75 mirror comparison (VTL vs COVTL).

Corpus
------
The 75 V1CV2 logatomes of Ohman (1966), JASA 39(1), 151-168:
5 vowels {a, e, i, o, u} x 3 voiced stops {b, d, g} x 5 vowels, synthesized
twice with the same JD3 reference speaker:

  * ``vtl75_library/``    - vtl-pipeline 0.1.0 (VocalTractLab 2.3 chain,
    .seg -> .ges -> .tract -> .wav), fixed intrinsic durations.
  * ``ohman75_library/``  - covtl-pipeline (COVTL polar model,
    vtl-synth 1.2.4 / covtl 1.2.6 on VTL 2.4), tvoy 175 ms / tcons 75 ms.

Both engines receive identical inputs and identical requested gesture
durations (V1 175 ms / closure 75 ms / V2 175 ms, 50 ms end silences).

Protocol constants follow the delivery manifests and Berthommier's
Interspeech 2025 prescriptions (arXiv:2505.22455): polar vowel targets
(rho, theta), occlusion centers at 0.2625 s (vtl, .seg timing) and
0.535 s (covtl, energy dip), LE measure points at dt = -40 / 0 / +40 ms
around the occlusion center with a +/-12 ms frame tolerance, and LPC
artifact guards (measurement band +/-700 Hz around the side anchor for
F2 (+/-900 Hz for F3), corridor spanning the two vowel anchors
+/-450 Hz for F2 (+/-600 Hz for F3)).

All paths are resolved relative to this file, so every script works from
a checkout of the repository without configuration.
"""

from __future__ import annotations

import csv
import io
import json
import math
import os
from typing import Dict, List, Optional, Tuple

import numpy as np

# --------------------------------------------------------------------------
# Repository layout
# --------------------------------------------------------------------------
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
OHMAN75 = os.path.join(REPO, "ohman75")

SIDE_DIRS = {
    "vtl": os.path.join(OHMAN75, "vtl75_library"),
    "covtl": os.path.join(OHMAN75, "ohman75_library"),
}
DATA_DIR = os.path.join(OHMAN75, "data")
FIGURES_DIR = os.path.join(OHMAN75, "figures")

# --------------------------------------------------------------------------
# Corpus and protocol constants
# --------------------------------------------------------------------------
VOWELS = ("a", "e", "i", "o", "u")
STOPS = ("b", "d", "g")

# Requested segment durations (seconds), identical for both engines.
DUR_V1 = 0.175
DUR_CLOSURE = 0.075
DUR_V2 = 0.175
DUR_SIL = 0.050

# Occlusion center: vtl - .seg timing (50 ms silence + 175 ms V1 + 37.5 ms);
# covtl - deepest energy dip of the synthesized items (delivery note).
OCCLUSION_CENTER = {"vtl": 0.2625, "covtl": 0.535}

# Fixed LE measure points around the occlusion center (ms) and frame search
# tolerance (ms). dt = 0 is interpolated between the two measured points.
LE_DT_MS = (-40, 0, +40)
LE_TOL_S = 0.012

# LPC artifact guards (Hz): measurement band around the side anchor, and
# corridor spanning the two vowel anchors.
BAND = {"F2": 700.0, "F3": 900.0}
CORRIDOR = {"F2": 450.0, "F3": 600.0}

# S-fit class threshold on |F2v2 - F2v1| (Hz): below it the item is flat.
FLAT_THRESHOLD_HZ = 100.0

# COVTL polar targets (rho, theta in degrees) - planning targets of the
# COVTL model, from ohman75_library/manifest.json.
VOWEL_TARGETS = {
    "a": (1.0, 180.0),
    "e": (1.0, 240.0),
    "i": (1.0, 300.0),
    "o": (1.0, 120.0),
    "u": (1.0, 60.0),
}
STOP_TARGETS = {
    "b": [{"target": "unique", "rho": 1.2, "theta_deg": 60.0}],
    "d": [{"target": "unique", "rho": 1.2, "theta_deg": 258.75}],
    "g": [{"target": "palatal", "rho": 1.1, "theta_deg": 345.0},
          {"target": "velar", "rho": 1.2, "theta_deg": 60.0}],
}


def items() -> List[str]:
    """The 75 item ids, sorted (a_b_a ... u_g_u)."""
    out = []
    for v1 in VOWELS:
        for c in STOPS:
            for v2 in VOWELS:
                out.append("%s_%s_%s" % (v1, c, v2))
    return sorted(out)


# --------------------------------------------------------------------------
# Manifest and formant loading
# --------------------------------------------------------------------------
_MANIFEST_CACHE: Dict[str, dict] = {}


def manifest(side: str) -> dict:
    """Delivery manifest of one side ('vtl' or 'covtl')."""
    if side not in _MANIFEST_CACHE:
        path = os.path.join(SIDE_DIRS[side], "manifest.json")
        with io.open(path, encoding="utf-8") as fh:
            _MANIFEST_CACHE[side] = json.load(fh)
    return _MANIFEST_CACHE[side]


def manifest_items(side: str) -> Dict[str, dict]:
    return {it["id"]: it for it in manifest(side)["items"]}


_F2_CACHE: Dict[Tuple[str, str], Tuple[np.ndarray, Dict[str, np.ndarray]]] = {}


def load_formants(side: str, item: str) -> Tuple[np.ndarray, Dict[str, np.ndarray]]:
    """Formant trajectories of one item: (t_s, {'F1','F2','F3'} arrays).

    NaN frames are the silence-masked periods: formant estimates there are
    meaningless and were removed by the post-processing chain.
    """
    key = (side, item)
    if key not in _F2_CACHE:
        path = os.path.join(SIDE_DIRS[side], "formants", item + "_F123.csv")
        t, cols = [], {"F1": [], "F2": [], "F3": []}
        with io.open(path, encoding="utf-8") as fh:
            for row in csv.DictReader(fh):
                t.append(float(row["t_s"]))
                for k in cols:
                    v = row[k]
                    cols[k].append(float(v) if v not in ("nan", "NaN", "") else math.nan)
        _F2_CACHE[key] = (np.array(t), {k: np.array(v) for k, v in cols.items()})
    return _F2_CACHE[key]


def anchors(side: str, item: str, formant: str = "F2") -> Tuple[float, float]:
    """(V1, V2) stable-plateau anchor values of one item (manifest metrics:
    medians over the stable windows of the vowel plateaus)."""
    met = manifest_items(side)[item]["metrics"]
    return float(met[formant + "_V1_hz"]), float(met[formant + "_V2_hz"])


# --------------------------------------------------------------------------
# LPC artifact guards and LE measure points
# --------------------------------------------------------------------------
def guard_ok(side: str, item: str, t_frame: float, value: float,
             formant: str = "F2") -> bool:
    """Band + corridor guard of one LPC measure (Berthommier 2025 protocol).

    * band: the measure must stay within +/-BAND of its side's anchor;
    * corridor: it must stay within the span of the two vowel anchors
      widened by +/-CORRIDOR - release bursts and voicing tails of rounded
      vowels fall outside and are rejected.
    """
    v1a, v2a = anchors(side, item, formant)
    anchor = v1a if t_frame < OCCLUSION_CENTER[side] else v2a
    if abs(value - anchor) > BAND[formant]:
        return False
    return min(v1a, v2a) - CORRIDOR[formant] <= value <= max(v1a, v2a) + CORRIDOR[formant]


def measure_frame(side: str, item: str, dt_s: float, formant: str = "F2",
                  tol_s: float = LE_TOL_S) -> Tuple[Optional[float], Optional[float]]:
    """Frame nearest to occlusion center + dt_s (within tolerance).

    Returns (t_frame, value); value is None when the frame fails the guard
    (the frame time is still returned for bookkeeping).
    """
    t, cols = load_formants(side, item)
    target = OCCLUSION_CENTER[side] + dt_s
    m = (t >= target - tol_s) & (t <= target + tol_s) & ~np.isnan(cols[formant])
    if not m.any():
        return None, None
    idx = np.where(m)[0]
    i = int(idx[np.argmin(np.abs(t[idx] - target))])
    tm, y = float(t[i]), float(cols[formant][i])
    return tm, (y if guard_ok(side, item, tm, y, formant) else None)


def consonant_group(item: str, dt_ms: int) -> str:
    """LE group label of one item at one measure point.

    /b/ and /d/ are their own groups; /g/ is split into its palatal [gp]
    (anchor vowel in {i, e}) and velar [gv] (anchor in {a, o, u}) variants
    following Berthommier (2025); '/g/ pooled' regroups both.
    """
    c = item[2]
    if c in "bd":
        return "/" + c + "/"
    v = item[0] if dt_ms <= 0 else item[4]
    return "[gp]" if v in "ie" else "[gv]"


def le_measure_points(side: str, item: str, formant: str = "F2") -> Dict[int, dict]:
    """LE measure points of one item: {dt_ms: {'t':, 'F2c':, 'F2v':}}.

    dt = -40 and +40 are measured on the LPC trajectory; dt = 0 (occlusion
    center, not observable) is interpolated linearly between them and is
    only available when both neighbors pass the guards.
    """
    v1a, v2a = anchors(side, item, formant)
    out: Dict[int, dict] = {}
    for dt_ms in (-40, 40):
        tm, y = measure_frame(side, item, dt_ms / 1000.0, formant)
        if y is None:
            out[dt_ms] = None
        else:
            fv = v1a if dt_ms < 0 else v2a
            out[dt_ms] = {"t": tm, "F2c": y, "F2v": fv,
                          "F2c_label": formant + "c"}
    if out.get(-40) and out.get(40):
        t1, t2 = out[-40]["t"], out[40]["t"]
        y1, y2 = out[-40]["F2c"], out[40]["F2c"]
        c0 = OCCLUSION_CENTER[side]
        out[0] = {"t": c0, "F2c": y1 + (y2 - y1) * (c0 - t1) / (t2 - t1),
                  "F2v": out[-40]["F2v"], "F2c_label": formant + "c"}
    else:
        out[0] = None
    return out


# --------------------------------------------------------------------------
# Locus-equation regression
# --------------------------------------------------------------------------
def regress(points: List[Tuple[float, float]]) -> Optional[dict]:
    """OLS locus equation F2c = a * F2v + b with SE(a), R2, locus b/(1-a)."""
    n = len(points)
    if n < 3:
        return None
    x = np.array([p[0] for p in points], dtype=float)
    y = np.array([p[1] for p in points], dtype=float)
    xm, ym = x.mean(), y.mean()
    sxx = ((x - xm) ** 2).sum()
    if sxx <= 0:
        return None
    a = ((x - xm) * (y - ym)).sum() / sxx
    b = ym - a * xm
    yhat = a * x + b
    ssres = float(((y - yhat) ** 2).sum())
    sstot = float(((y - ym) ** 2).sum())
    r2 = 1.0 - ssres / sstot if sstot > 0 else 0.0
    se = math.sqrt(ssres / max(n - 2, 1) / sxx)
    locus = b / (1.0 - a) if abs(1.0 - a) > 1e-9 and b / (1.0 - a) > 0 else None
    return {"a": a, "b": b, "se": se, "r2": r2, "n": n, "locus_hz": locus}


# --------------------------------------------------------------------------
# F2 S-fit summary parsing (the page carries the delivered fit banners)
# --------------------------------------------------------------------------
def parse_fit_summaries(html_path: str) -> Dict[str, dict]:
    """Parse the 75 'F2 S-fit' banners of comparison75_en_embedded.html.

    Each card carries the delivered fit summary of both sides: model class
    (logistic S / Gompertz S / linear / flat (V1=V2) / undetermined /
    undet. (n.o.)), R2 and the T10-90 transition duration in ms ('-' for
    flat items). This extracts the delivered values - the fitting itself
    was performed by the page generator (see ARCHITECTURE.md).
    """
    import html as _html
    import re as _re

    with io.open(html_path, encoding="utf-8") as fh:
        text = fh.read()
    rows = []
    for m in _re.finditer(r'<div class="fit-row">(.*?)</div>', text, _re.S):
        stripped = _re.sub(r"<[^>]+>", " ", m.group(1))
        stripped = _re.sub(r"\s+", " ", stripped)
        rows.append(_html.unescape(stripped).replace("\xa0", " ").strip())
    side_pat = _re.compile(
        r"(VTL|COVTL): (.*?) \u00b7 R\u00b2 ([0-9.]+) \u00b7 T10\u201390 "
        r"([^ \u00b7]+)(?: ms)?")
    out: Dict[str, dict] = {}
    ids = items()
    idx = 0
    for row in rows:
        sides = {mm.group(1): mm.groups()[1:] for mm in side_pat.finditer(row)}
        if "VTL" not in sides or "COVTL" not in sides:
            continue
        if idx >= len(ids):
            break
        item = ids[idx]
        idx += 1
        rec = {}
        for key, side in (("vtl", "VTL"), ("covtl", "COVTL")):
            model, r2, t = sides[side]
            t = t.rstrip("ms ").strip()
            rec[key] = {
                "model": model.strip(),
                "r2": float(r2),
                "t10_90_ms": float(t) if t and t != "\u2014" and t != "-" else None,
            }
        out[item] = rec
    if len(out) != 75:
        raise ValueError("expected 75 fit banners, parsed %d" % len(out))
    return out


# --------------------------------------------------------------------------
# Misc
# --------------------------------------------------------------------------
def write_json(path: str, data) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with io.open(path, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(data, fh, ensure_ascii=False, indent=2)
        fh.write("\n")


def write_csv(path: str, header: List[str], rows: List[List]) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with io.open(path, "w", encoding="utf-8", newline="") as fh:
        wr = csv.writer(fh)
        wr.writerow(header)
        for r in rows:
            wr.writerow(r)
