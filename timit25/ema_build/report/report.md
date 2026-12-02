# TIMIT-25 EMA edition — QA report

Date: 2026-12-01 (campaign synthesized and delivered the
same day). Environment: Linux sandbox, 2 CPUs, Python 3.12.16,
vocaltractlab-cython 0.0.17 with the EMA kit's JD3.speaker
(sha256 a583bdaaa7ffe216…, 92,938 bytes),
ffmpeg 7.1.5. Patches applied on fresh clones of both pipelines:
`vtl_to_ema.patch` / `vtl_to_ema_vtl_pipeline.patch` — **57/57 tests passed
on both sides**; the EMA work is **render-only** (no re-synthesis: the
kept `tract/` dossier is the sole articulatory input, per the audit
*audit_timit25_recalcul_ema.pdf*).

## What was built

1. `comparison_ema.html` — the TIMIT-25 comparison page extended with the
   six-coil EMA overlay videos (100 fps, USC-TIMIT labels), the F2 strips
   (unchanged, from `campaign_data.json`) and the new TDx strips.
2. `comparison_embedded_ema.html` — the same page as ONE self-contained
   file (50 coil videos + 50 WAVs inlined; size below).
3. `ema_build/videos_ema/` — the 50 coil-overlay MP4s.
4. `ema_build/ema_tracks/tdx.json` — the 50 TDx tracks + correlations.
5. `README.md` — extended with the EMA section, layout, credits.

## Render (Phase B) — 15,957 video frames at 100 fps

50 videos, wall time 34 min on 2 workers,
39.2 MB total, 15,957 frames (every 4th 400 Hz tract
frame — one tract state per video frame, no interpolation). Multi-pass dot
drawing (all white rings → all colored dots → all labels) so no ring can
erase a neighbouring dot; labels use the USC-TIMIT aliases (T1→TT, T2→TB,
T3→TD, JAW→JT) in the render layer only — the tracker API, CSV and tests
keep the coil names. Per-video frames/time/size: `render_times.json`.

## Pixel QC (Phase B/D2) — 49/50 PASS

Per video: 3 sampled frames at 10/50/90 %, six coils detected by RGB match
(sum |RGB diff| < 40, >= 20 px — the kit tool's thresholds), a label text
block upper-right of each dot, motion sanity < 400 px between picks.
Failures to review:
- **covtl/011_swing_your_arm_as_high_as_you_can.mp4** — missing T1@f365, labels ok, move 137.3px

Known documented exception (chroma 4:2:0): when two tongue coils coincide
spatially at a sampled frame, the top dot covers the lower one — the rim
that carries the second color is blurred by chroma subsampling. The coil
passes at the other sampled frames of the same video; this is a rendering
physics limitation, not a tracking failure.

## TDx protocol (Phase C) — F2-homogeneous

EMA coil T3 (tongue dorsum) x coordinate, v2 material-point tracker on the kept .tract files (400 Hz, mode=vtl, JD3); every 4th frame (100 Hz) linearly interpolated onto the F2 10 ms grid; silence gate identical to the campaign F2 (track_f2.py: peak-normalized WAV, 16 kHz resampling, pre-emphasis 0.97, 25 ms window / 10 ms hop RMS, -45 dB rel. peak; silent frames = gaps); smoothing identical to the F2 cleanup (5-frame centered median, Savitzky-Golay 9/2 on runs >= 9 frames, endpoints raw, gaps untouched); corr(TDx, F2) = Pearson r on frames where both defined

**Silence-gate verification (exact).** The gate was recomputed with the
campaign's own `track_f2.py` code (code-identical, including its
pre-emphasis-before-RMS quirk) and checked against the stored F2 masks:
**frame count equal and `silent_frac` equal at 4-decimal rounding on all
50 sides** — the masks are identical, not merely similar.

**voiced_frac (TDx non-silent vs F2 non-null).** The kit's ±2% acceptance
is **not met as written**: 43/50 sides differ by more than 2% (max
30.2%). This is not a gate mismatch (the
silence masks are identical) but the F2 cleanup nulling *unstable
estimates* (600 Hz deviation gate + continuity re-locks) on non-silent
frames — strongest on the VTL side, whose glottal source carries
`f0_flutter` 25 + aspiration (see the campaign's glottal-source table):
VTL deltas +0.8…+30.2%, COVTL deltas
-0.8…+11.4%. The TDx track is a
physical coordinate — defined on every non-silent frame by design.

## corr(TDx, F2) — weak and side-asymmetric, documented

Mean **+0.25**, range -0.25…+0.84,
|r| ≥ 0.6 on **6/50** tracks — the kit's ≥ 0.6 target is met on a
minority only. The sign convention is correct (no flip needed: 001/vtl,
/i/-fronted, reaches +0.84). Per-sentence
table (full diagnostics: `coil_diagnostics_*.json`):

| n | side | F2 voiced | TDx voiced | Δ voiced | corr(TDx,F2) | corr(TDy,F2) | TDx cm |
|---|---|---|---|---|---|---|---|
| 001 | vtl | 76.7% | 95.6% | +18.9% | +0.84 | +0.70 | 0.93–2.52 |
| 001 | covtl | 70.6% | 73.3% | +2.7% | +0.01 | +0.18 | 0.96–2.65 |
| 002 | vtl | 93.2% | 94.0% | +0.8% | +0.42 | -0.48 | -0.34–1.62 |
| 002 | covtl | 76.3% | 78.8% | +2.4% | +0.09 | +0.20 | 1.04–2.94 |
| 003 | vtl | 79.7% | 94.8% | +15.0% | +0.14 | -0.67 | 0.54–1.79 |
| 003 | covtl | 72.9% | 72.5% | -0.3% | -0.04 | -0.11 | 1.69–3.05 |
| 004 | vtl | 78.2% | 94.0% | +15.8% | +0.65 | +0.03 | 1.18–3.06 |
| 004 | covtl | 69.5% | 72.1% | +2.6% | +0.24 | +0.39 | 0.67–3.01 |
| 005 | vtl | 69.3% | 97.5% | +28.2% | +0.38 | -0.11 | 1.76–2.69 |
| 005 | covtl | 73.3% | 75.8% | +2.5% | +0.42 | +0.38 | 1.55–2.88 |
| 006 | vtl | 72.3% | 96.6% | +24.4% | +0.58 | +0.26 | 1.16–3.40 |
| 006 | covtl | 70.7% | 75.3% | +4.6% | +0.21 | +0.39 | 0.75–3.01 |
| 007 | vtl | 61.1% | 86.8% | +25.8% | +0.48 | +0.35 | 1.24–3.39 |
| 007 | covtl | 71.4% | 76.9% | +5.5% | +0.19 | +0.27 | 1.20–3.05 |
| 008 | vtl | 82.1% | 97.5% | +15.4% | +0.72 | -0.17 | 0.32–2.95 |
| 008 | covtl | 74.9% | 76.6% | +1.7% | +0.06 | +0.16 | 0.74–2.90 |
| 009 | vtl | 89.5% | 96.1% | +6.5% | +0.70 | +0.41 | 1.55–3.39 |
| 009 | covtl | 63.3% | 63.9% | +0.6% | +0.12 | -0.05 | 1.24–2.73 |
| 010 | vtl | 85.0% | 96.8% | +11.8% | +0.51 | +0.07 | 1.27–3.14 |
| 010 | covtl | 58.3% | 63.2% | +4.8% | -0.11 | +0.30 | 0.68–2.78 |
| 011 | vtl | 66.4% | 96.3% | +29.9% | +0.42 | +0.15 | 1.06–3.38 |
| 011 | covtl | 69.3% | 72.0% | +2.7% | -0.04 | +0.11 | 1.04–3.02 |
| 012 | vtl | 75.5% | 96.2% | +20.7% | +0.44 | +0.16 | 0.51–2.41 |
| 012 | covtl | 77.3% | 79.5% | +2.2% | -0.21 | -0.09 | 0.67–2.48 |
| 013 | vtl | 73.8% | 97.6% | +23.8% | +0.03 | +0.16 | 0.75–3.07 |
| 013 | covtl | 77.3% | 83.0% | +5.7% | +0.23 | +0.51 | 1.13–2.99 |
| 014 | vtl | 69.8% | 97.0% | +27.1% | +0.63 | +0.20 | 0.60–3.01 |
| 014 | covtl | 70.4% | 74.0% | +3.6% | -0.10 | +0.19 | 0.73–2.84 |
| 015 | vtl | 83.7% | 97.3% | +13.6% | +0.33 | -0.18 | 0.71–2.69 |
| 015 | covtl | 63.9% | 65.8% | +1.9% | -0.17 | +0.03 | 0.47–2.79 |
| 016 | vtl | 76.7% | 97.3% | +20.6% | +0.54 | -0.02 | 0.67–2.50 |
| 016 | covtl | 70.4% | 73.8% | +3.4% | -0.02 | +0.12 | 0.62–2.85 |
| 017 | vtl | 73.4% | 96.9% | +23.4% | +0.49 | -0.18 | -0.62–1.44 |
| 017 | covtl | 65.7% | 73.2% | +7.5% | -0.18 | +0.06 | 0.67–2.93 |
| 018 | vtl | 78.2% | 96.5% | +18.3% | +0.50 | +0.08 | 0.27–2.53 |
| 018 | covtl | 62.5% | 66.9% | +4.4% | -0.15 | +0.20 | 1.05–2.44 |
| 019 | vtl | 76.2% | 97.1% | +20.9% | +0.48 | -0.01 | 1.13–3.05 |
| 019 | covtl | 63.2% | 67.2% | +4.0% | +0.21 | +0.12 | 1.06–2.92 |
| 020 | vtl | 73.4% | 96.3% | +22.9% | +0.04 | -0.36 | 1.18–2.88 |
| 020 | covtl | 64.6% | 76.0% | +11.4% | -0.25 | +0.01 | 0.52–2.75 |
| 021 | vtl | 82.4% | 97.1% | +14.6% | +0.49 | +0.07 | -0.54–1.43 |
| 021 | covtl | 75.6% | 74.8% | -0.8% | -0.12 | +0.27 | 0.41–2.51 |
| 022 | vtl | 74.1% | 87.3% | +13.3% | +0.11 | -0.15 | 1.02–3.08 |
| 022 | covtl | 73.3% | 72.7% | -0.6% | -0.01 | +0.38 | 1.05–2.81 |
| 023 | vtl | 66.5% | 96.7% | +30.2% | -0.03 | -0.19 | 0.34–2.40 |
| 023 | covtl | 56.5% | 62.4% | +5.9% | +0.42 | +0.42 | 0.91–2.99 |
| 024 | vtl | 76.6% | 96.0% | +19.4% | +0.62 | -0.23 | 0.76–2.78 |
| 024 | covtl | 64.1% | 70.9% | +6.7% | +0.26 | +0.54 | 1.05–2.87 |
| 025 | vtl | 80.6% | 95.7% | +15.0% | +0.57 | -0.41 | 1.39–3.73 |
| 025 | covtl | 65.0% | 68.6% | +3.6% | +0.33 | +0.39 | 0.43–2.88 |

Coil-coordinate diagnostics — mean corr(F2, coordinate) per side
(13 computed: 6 coils x {x, y} + TDr the dorsum radial distance; 10 shown,
the full set is in `coil_diagnostics_*.json`):

| side | TTx | TBx | TBy | TDx | TDy | TDr | ULx | LLx | JTx | JTy |
|---|---|---|---|---|---|---|---|---|---|
| vtl | +0.13 | +0.45 | +0.09 | +0.44 | -0.02 | +0.43 | -0.11 | -0.03 | +0.09 | +0.14 |
| covtl | -0.04 | +0.07 | +0.28 | +0.05 | +0.21 | +0.13 | +0.05 | +0.07 | +0.05 | +0.13 |

Phonetic reading of the asymmetry: the VTL side spends most of each
sentence in vowel plateaus reached with critically-damped gestures, so
the ANTERIOR tongue positions track the vowel targets that also set F2 —
mean corr(F2, TBx) +0.45
and corr(F2, TDx) +0.44,
up to +0.84 per sentence. The COVTL side's structural coarticulation keeps
the dorsum in permanent S-shaped transitions, and its F2 is shaped as much
by constriction degree and lip configuration as by dorsum position: the
best covtl-side coordinates are the tongue HEIGHTS — corr(F2, TBy)
+0.28, corr(F2, TTy)
+0.28 — while its
TDx reaches only
+0.05: a single
dorsum x coordinate under-determines covtl F2, exactly what the
coil-coordinate table shows. Sentences dominated by lip rounding
("roll", "wall"), /l/-/r/ constriction ("lively", "lawyers",
"millionaires") or jaw-carried vowels sit at the low end on both sides.

## Speaker A/B test

The campaign's four synthesis-time JD3 copies are byte-identical (sha256
e1e592da…, 91,067 bytes — recorded on the campaign page); the EMA kit
requires the wheel's JD3 to be its audited copy (sha256 a583bdaa…, 92,938
bytes). Measured on sentences 001 + 003, both sides, all six coils: the
two speaker files produce **identical EMA tracks (max |Δ| =
0.0000 cm)** — same anatomy, different file formatting.
`speaker_ab_test.json` carries the raw per-key maxima.

## Patch integrity (post-delivery audit)

The EMA patch was applied on fresh clones and left untouched:

- **vtl side**: applied through the installer's best path — `git apply
  vtl_to_ema_vtl_pipeline.patch` — and all installed files are
  **byte-identical to a fresh `git apply` of the kit's patch on a clean
  clone** (verified by re-application on a fresh clone + SHA-256).
- **covtl side**: the kit's patch no longer applies on the current
  upstream HEAD (its `vtl_synth/cli/main.py` hunk predates the 1.2.5/1.2.6
  console-pin releases), so `install.py` took its **designed fallback** —
  direct copy of the kit's canonical `files/` — and all installed files
  are byte-identical to the kit's copies.
- The three vtl files whose kit `files/` copies differ from the applied
  state differ by **line endings only** (CRLF in the fallback copies, LF as
  applied by git): `diff --strip-trailing-cr` = 0 on all three.
- The USC-TIMIT label aliases and the three-pass dot drawing are **not in
  the patched modules** (grep: no TT/TD labels, no multipass in the
  applied `ema_overlay.py`) — they live in the external render script
  `scripts/render_ema_videos.py`, per the kit's instruction (alias at the
  render layer; the tracker API, CSV and tests keep T1/T2/T3/UL/LL/JAW).
- Re-validated after delivery: `pytest tests/test_ema.py` — **57/57 passed
  on both sides**; the kit's `check_anchor_quality.py` — **PASS** on
  sentence 001 both sides (per-coil max step well under the 0.14 cm/frame
  cap, zero layer changes, 100% glued, posture repeatability 0.093 cm).
- **Displayed = the patch's own output**: the videos draw the positions
  of the patched module's `tracked_coil_positions` (its single source of
  truth). The patch's own CLI (`tract-to-ema`) CSV compared to the
  rendered trajectories on 001 both sides: max |Δ| = 0.00005 cm — the
  CSV's 4-decimal rounding — i.e. identical. Only presentation differs
  from the stock overlay renderer (USC-TIMIT labels, three-pass drawing
  order); the positions, colors, dot radius and the calibrated cm→SVG
  transform are the patch's own.

## Self-contained page

`comparison_embedded_ema.html` inlines all 50 coil MP4s + 50 WAVs as base64
data URIs — **71.4 MB, under the 120 MB budget**; the embed pass reports no
leftover non-data `src` attribute, and no external resource (fonts, scripts)
is referenced anywhere in the page.

## Browser QA (headless Chromium, both variants)

- **Canvas rendering**: 100/100 canvases (50 F2 + 50 TDx) verified drawn by
  pixel inspection of each canvas — on the relative-path page, on the
  self-contained page, **and after an offline reload** (`set offline on` +
  reload: still 100/100, first video `readyState 4` at 960x840).
- **Simultaneous playback**: "Play both from start" clicked on card 001 —
  both videos start at the same instant, each runs at its own pace (VTL
  ends at 1.61 s, COVTL 2.57 s), the live *pace gap* readout updates (696
  ms at the sampling instant), and the F2 + TDx cursors each track their
  own player (VTL at 100% after ending, COVTL at 89.6%).
- **Responsive (375 px)**: viewport 375x812 — zero page-level horizontal
  overflow, zero card with internal horizontal scroll, strips rescale
  (canvas 288 px wide) — `browser_qa_mobile_375.png`.
- **Desktop**: 1440x900 — `browser_qa_desktop.png`.
- Zero page errors and zero console messages on every load above.

## File inventory (ema_build/)

- `videos_ema/vtl/`, `videos_ema/covtl/` — 25 + 25 MP4s, USC-TIMIT labels
- `ema_tracks/tdx.json` — hop, method, per-sentence per-side TDx + stats
- `report/` — render_times.json, qc_pixels.json, speaker_ab_test.json,
  coil_diagnostics_*.json, report.md, project_memory.md
- `ema_tracks/_cache/` — per-side cached T3 x trajectories (100 Hz) used
  to rebuild tdx.json incrementally
