# TIMIT-25 — third modality: the real USC-TIMIT F1 (MRI + measured EMA)

The two simulated modalities of the EMA edition gain a third, **real**
reference: speaker **F1 of the USC-TIMIT corpus** (Narayanan et al. 2014)
speaking the same 25 TIMIT prompts — the very sentences the campaign ids
were drawn from (confirmed by the corpus `.trans` of block 001_005: texts
and order match ids 001–005). Deliverable:
**`comparison_usctimit.html`** (+ self-contained
`comparison_embedded_usctimit.html`), 75 coil videos total.

## Inputs

Four uploaded archives (one is a byte-identical duplicate of another, noted):
EMA session — `usctimit_ema_f1_001_005-wav-ema.zip` (5 wav 22.05 kHz) +
`usctimit_ema_f1_006_010-ema-mat.zip` (5 `.mat`, 7 channels each: AUDIO
22.05 kHz + six coils TT/TB/TD/JAW/UL/LL at 100.08 Hz, mm, +x anterior,
+y superior); MRI session — `usctimit_mri_f1_001_005-mri.zip` (5 avi,
h264 68×68 @ 25 fps) + `usctimit_mri_f1_001_005-wav-mri.zip` (5 wav
20 kHz; same content as the EMA blocks' sentences but a **separate
recording session**: 18.40 s vs 19.07 s on block 001_005 — the sessions
must be realigned). Tools: **FBerthommier/usctimit-articulatory-tools**
(cloned at v-current), deps installed (torch 2.15 CPU, torchaudio CPU,
tslearn 0.10, dtw-python, torchcrepe with bundled weights).

## Block-level realignment, then sentence cut (as requested)

Per block of 5 sentences, the two session recordings are aligned **before
cutting**:

- **Block 001_005 — SPARC-based CTW (the requested method).** The SPARC
  articulatory inversion (WavLM-large, 12 channels @ 50 Hz) of both session
  recordings, then CTW (tslearn) between the two estimates — using the
  repository's **committed fixtures** `tests/fixtures/sparc_{ref,tar}_ema.npy`
  (SPARC outputs of exactly this block; shapes match the two wavs at 50 Hz).
  Reproduced QC: **inter-session shift absorbed at the end +34 frames
  (+0.68 s)** — exactly the value documented in the tools README — and a
  12-channel mean **|r| = 0.762** (README: 0.77, max 0.843 vs 0.85).
- **Blocks 006_010–021_025 — block-level speech-continuous MFCC audio-DTW
  (redone after a first per-sentence attempt left visible frozen
  stretches).** The SPARC path needs `microsoft/wavlm-large` (~1.26 GB) +
  the linear model from the Hugging Face hub; **HF answered HTTP 429 to
  every request for the whole session** (edge block: API, resolve, git
  clone, hf-mirror redirect — a patient retry loop across > 55 min could
  not get through). The fallback is the repository's **other validated
  inter-session technique** — the audio DTW of `usc_tools/warp/wrapvideo.py`
  (MFCC 20 + Δ + ΔΔ, z-normalized, hop 256 @ 22.05 kHz, dtw-python
  symmetric2) — restructured to be **block-level and plateau-free**:
  1. **one DTW per block of 5 sentences** on the speech-continuous
     streams: the validated sentence gate (−32 dB, 100 ms median) finds
     exactly 5 clusters on **both** session recordings (per-sentence
     durations match across sessions); the MFCC frames of the 5 clusters
     (+/− 200 ms pad, which covers the cut margins) are concatenated per
     session and aligned by a single DTW through the five sentences, in
     order — no per-sentence free endpoints, and the long inter-sentence
     silences (which wrecked the naive full-block DTW: it spent the MRI
     sentences on the EMA silences) are excluded because they are never
     rendered;
  2. densification in the style of `usc_tools.align.ctw.ctw_ref_to_tar`
     (mean target index per reference frame, linearly interpolated);
  3. **sentence-anchor blend + slope guarantee**: the DTW map is blended
     (60/40) with the piecewise-linear map of the 5 cluster pairs (never
     degenerate), then projected onto slope in [0.2, 4.0] frames/frame —
     the MRI always advances at ≥ 0.2× real time, so long frozen stretches
     are impossible **by construction**;
  4. the inter-sentence gaps (outside the cut windows, never rendered) are
     bridged linearly.
  Why the redo was needed: the first per-sentence variant (independent DTW
  per sentence pair) left **frozen MRI stretches of up to 0.95 s** on ten
  sentences (6, 8, 10, end of 11, 12, 14, 20, 22, 23, 25) — the per-sentence
  DTW's free endpoints could hold one MRI frame through a whole stretch
  (the EMA dots kept moving, so only the background was affected). The
  block-level + slope-guaranteed variant holds the **worst frozen stretch
  at 0.06 s** — the level of the SPARC-CTW reference block (0.02–0.06 s).
  Per-sentence QC (distinct MRI frames used/available, longest frozen
  stretch):

| block | method | MRI frames used (used/available per sentence) | max frozen |
|---|---|---|---|
| 001_005 | SPARC CTW (fixtures) | 32/58/37/60/58 (near-full) | 0.02–0.06 s |
| 006_010 | block-level MFCC DTW + anchor blend + slope | 59/57, 51/43, 63/67, 47/42, 50/47 | < 0.01 s |
| 011_015 | block-level MFCC DTW + anchor blend + slope | 47/46, 78/69, 63/62, 55/48, 45/44 | < 0.01 s |
| 016_020 | block-level MFCC DTW + anchor blend + slope | 68/61, 61/56, 46/43, 49/47, 59/52 | < 0.01 s |
| 021_025 | block-level MFCC DTW + anchor blend + slope | 46/45, 23/47, 54/53, 56/45, 59/56 | < 0.01 s |

The CTW path warps the **MRI video onto the EMA timeline** (per EMA-session
instant: SPARC ref frame → CTW → MRI 25 Hz frame, linear blend between
neighbouring frames — `video_ema_irm.video_frame_at` logic); the measured
EMA and its audio stay native. The end drifts are consistent with the
session-duration differences (more trailing silence in the MRI session).

## Sentence cut, silences reduced

Noise-robust gate on the EMA-session audio (RMS 25 ms/10 ms → **100 ms
median** — the EMA recording carries equipment transients ~30 dB above its
silence floor → fixed gates fail; gate at **−32 dB** rel. peak; runs merged
across pauses < 0.40 s — block 006_010 has a 0.28 s intra-sentence pause;
clusters ≥ 0.30 s — drops block 001_005's trailing 0.09 s "why" false start
of sentence 006). Cut = cluster ± **100/150 ms** margins, clipped at
mid-gaps. **Validated against the corpus `.trans` of block 001_005**:
5/5 sentences found in order, texts = campaign ids 001–005, boundary
deviations ≤ 92 ms (soft /s/ tails at −32 dB).
Every block yielded exactly 5 substantial clusters → 25 sentences mapped
1:1 in order onto campaign ids 001–025. Per-sentence EMA caches at exactly
100.00 Hz (repo readers: NaN interp + 8 Hz Butterworth) + cut WAVs
(22.05 kHz PCM16) in `usctimit_build/`.

## Rendering — same format as the 50 synthetic videos

960×840 canvas, **100 fps**, one measured EMA frame per video frame,
H.264 yuv420p + AAC (same encoder settings). Background: the 68×68 MRI
frame (CTW-warped onto EMA time) upscaled to 840×840 and mirrored so the
face looks right — the orientation of the synthetic sagittal renders
(anterior right, superior up; verified by dot detection: TD left of TB
left of TT, UL above LL). Overlay: the six measured coils projected by the
repository's calibrated plot2irm recipe (×1.4 to the 840 panel; blocks
  2–5 additionally get the phase-correlation head registration vs the
  001_005 reference — shifts 006_010: (-1,-0) px; 011_015: (1,0) px; 016_020: (2,-2) px; 021_025: (0,-1) px, confidences
  0.93–0.99 documented by the tools). Dots: same three-pass style
(white rings r+2, colored dots r=8 black outline, USC-TIMIT labels
TT/TB/TD/UL/LL/JT, DejaVu Bold 14) — the labels get a thin white stroke,
the only adaptation (dark MRI background).

**Validation against the repository's own flagship**: the repo composite
renderer (`video_ema_irm.py`) was run on block 001_005 (its SPARC steps fed
with the same fixtures) and its projected pellets compared to this render's
at the same EMA instant: **all six coils within 1.1 px** (at the flagship's
600-px scale) — the overlay reproduces the repository's validated
projection exactly (up to the 1.4 panel scale).

**Pixel QC: 25/25 videos pass** the 6/6-coil detection on 3
sampled frames each + label-block + motion checks
(`report/qc_pixels_usctimit.json`).

## F2 / TDx — same protocol, third column

F2: the campaign tracker (`track_f2.py`, LPC 12 @ 16 kHz, 25 ms/10 ms,
continuity, −45 dB silence gate) on the cut EMA-session WAVs. TDx: the
measured TD x (mm → cm, +x anterior — same axis convention as the
synthetic T3) → 100 Hz → 10 ms grid; identical gate + smoothing; Pearson r
on the frames where both are defined. **Real mean corr(TDx, F2) = +0.36**
(|r| ≥ 0.6 on 5/25) — between the two engines
(VTL +0.44, COVTL +0.05).
The coil-coordinate diagnostics (same 13 coordinates) show what the single-x
protocol misses on the real speaker: **F2 follows the dorsum height and
radial distance at least as well as its x** — mean corr **TDr -0.51** **TDy +0.44** **TDx +0.36** **TBy +0.33**
(vs TDx +0.36) —
the coarticulation + lip-rounding signature a production model must
reproduce. Per-sentence table:

| n | real F2 (Hz) | voiced | TDx (cm) | corr real | corr VTL | corr COVTL |
|---|---|---|---|---|---|---|
| 001 | 1290–3169 | 94% | -4.34–-3.44 | +0.34 | +0.84 | +0.01 |
| 002 | 1280–3190 | 98% | -4.83–-3.50 | +0.78 | +0.42 | +0.09 |
| 003 | 1421–2998 | 92% | -4.63–-3.60 | +0.61 | +0.14 | -0.04 |
| 004 | 1344–3146 | 95% | -4.69–-3.26 | +0.48 | +0.65 | +0.24 |
| 005 | 1387–3124 | 93% | -4.02–-3.23 | +0.26 | +0.38 | +0.42 |
| 006 | 1051–3034 | 96% | -4.75–-3.26 | +0.36 | +0.58 | +0.21 |
| 007 | 1113–3007 | 99% | -4.56–-3.38 | +0.41 | +0.48 | +0.19 |
| 008 | 1183–3121 | 96% | -4.83–-3.37 | +0.56 | +0.72 | +0.06 |
| 009 | 1189–3196 | 100% | -4.54–-3.26 | +0.31 | +0.70 | +0.12 |
| 010 | 1232–3267 | 97% | -4.81–-3.25 | +0.15 | +0.51 | -0.11 |
| 011 | 1455–3106 | 97% | -4.77–-3.26 | +0.51 | +0.42 | -0.04 |
| 012 | 1068–2976 | 99% | -5.04–-3.37 | +0.12 | +0.44 | -0.21 |
| 013 | 1538–3114 | 93% | -4.46–-3.42 | +0.73 | +0.03 | +0.23 |
| 014 | 851–3027 | 94% | -4.71–-3.48 | -0.04 | +0.63 | -0.10 |
| 015 | 1141–3086 | 96% | -4.79–-3.46 | +0.09 | +0.33 | -0.17 |
| 016 | 941–3134 | 93% | -4.89–-3.40 | -0.01 | +0.54 | -0.02 |
| 017 | 955–3058 | 85% | -4.79–-3.31 | +0.52 | +0.49 | -0.18 |
| 018 | 1217–3002 | 91% | -4.32–-3.27 | +0.27 | +0.50 | -0.15 |
| 019 | 867–3075 | 77% | -4.63–-3.39 | +0.06 | +0.48 | +0.21 |
| 020 | 1095–3138 | 93% | -4.52–-3.47 | +0.23 | +0.04 | -0.25 |
| 021 | 1036–3335 | 91% | -4.29–-3.27 | +0.09 | +0.49 | -0.12 |
| 022 | 1396–3250 | 94% | -4.18–-3.27 | +0.61 | +0.11 | -0.01 |
| 023 | 1103–3120 | 92% | -4.29–-3.38 | +0.56 | -0.03 | +0.42 |
| 024 | 1048–3222 | 97% | -4.40–-3.55 | +0.31 | +0.62 | +0.26 |
| 025 | 1209–2988 | 90% | -4.60–-3.31 | +0.63 | +0.57 | +0.33 |

Real durations after silence reduction: 1.24–2.74 s
(mean 2.01 s, total 50.1 s).

## Known limits (documented, not hidden)

- **Projection limits** (the tools' own audit, `AUDIT_PROJECTION_EMA_IRM.md`):
  two affine groups with fixed anisotropic scales instead of the corpus
  paper's single rigid transform, translation-only registration (no
  rotation), TT ~5 mm behind the anatomical tip. The composite is an
  overlay demonstrator; the analyses use the raw measured EMA (no limits).
- **Method mix**: block 001_005 realigned by SPARC-CTW (fixtures, the
  README's documented values reproduced); blocks 2–5 by the repo's audio
  MFCC-DTW because HF was unreachable (429) for the whole session. The two
  produce the same kind of map; the mix is per-block and recorded in
  `work/usctimit/ctw/qc_ctw.json` + `render_meta_*.json::ctw_source`.
- Sentence boundaries are validated against `.trans` on block 001_005 only
  (the only `.trans` provided); blocks 2–5 rely on the validated gate.
- The MRI wavs were not used for F2 (scanner noise); the real modality's
  F2 is measured on the EMA-session audio, its own recording.

## Browser QA

Headless Chromium (agent-browser): 25 cards × 3 panels, 3-column grid
(1-column ≤ 760 px), **150/150 canvases drawn** (75 F2 + 75 TDx), 75 videos
+ 75 audios wired, no console error, no horizontal overflow at 375 px,
sync-bar drives the three players. The embedded variant inlines all 150
media files (budget < 120 MB, checked at build time).
