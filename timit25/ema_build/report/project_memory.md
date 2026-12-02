# Project memory — TIMIT-25 EMA campaign (sandbox)

## Paths (this sandbox ↔ the kit's authoring machine)

- campaign dossier: `/home/z/my-project/download/vtl_vs_covtl_timit25/`
  (kit: `P:\patch-ema\vtl_vs_covtl_timit25\vtl_vs_covtl_timit25\`)
- patched clones: `/home/z/my-project/work/ema/{covtl-pipeline,vtl-pipeline}`
  (kit: `D:\covtl-pipeline`, `P:\vtl-pipeline`; the kit's
  `PYTHONPATH=...\tests\_shim` cairo stub is NOT needed on this Linux —
  libcairo2 is present)
- kit (unzipped): `/home/z/my-project/work/ema/timit25-ema-kit/`
- scripts: `/home/z/my-project/scripts/` — render_ema_videos.py,
  tdx_build.py, qc_ema_videos.py, diagnostics_coils.py,
  speaker_ab_test.py, build_html_ema.py, embed_html_ema.py,
  write_readme_ema.py, write_report_ema.py
- python: 3.12.16, venv `/home/z/.venv`; wheel `vocaltractlab-cython`
  **0.0.17** — its stock JD3.speaker is e1e592da… (91,067 B); the kit's
  audited JD3 (a583bdaa…, 92,938 B) was restored over it — **the two
  produce identical EMA tracks** (max |Δ| = 0.0000 cm, sentences
  001+003 both sides), so either is safe

## TDx protocol (do not re-derive)

T3 (dorsum) x in cm via `tracked_coil_positions` (material-point tracker,
mode=vtl), every 4th frame (100 Hz) → `np.interp` onto the F2 10 ms grid →
silence gate re-run from `track_f2.py` VERBATIM (note: its RMS gate runs
on the PRE-emphasized 16 kHz signal — the code, not its comment, is the
reference) → gaps stay gaps → median 5 (gap-aware, no deviation gate on
TDx: it is a physical coordinate) → Savitzky-Golay 9/2 on runs ≥ 9,
endpoints raw. Verification that always must pass: `round(silent.mean(),
4) == f2[side].silent_frac` (17/vtl sits exactly on the round-half
boundary — compare ROUNDED values, never a bare epsilon).

## Gotchas (learned the hard way)

- **ffmpeg 7**: `ffmpeg -i` no longer prints a `frame=` field — the kit's
  `coil_pixel_check.py` dies with "cannot read frame count"; count frames
  with `ffprobe -count_frames` (qc_ema_videos.py does).
- **The kit's ±2% voiced_frac acceptance** fails by construction on the
  vtl side (flutter → F2 deviation-gate nulls on non-silent frames, up to
  30%); the correct identity check is the SILENT mask, which matches
  exactly on all 50 sides.
- **corr(TDx, F2) ≥ 0.6 is not achievable** on most tracks (mean
  +0.25, 6/50 above 0.6): document, do not tune the
  protocol to chase the number — the twelve-coordinate diagnostics show
  why (covtl F2 is carried by constriction degree + lips, not dorsum x
  alone).
- **Patch integrity** (audited post-delivery): vtl side = clean `git apply`
  of the kit's .patch (byte-identical to a re-application on a fresh
  clone); covtl side = the .patch no longer applies on upstream HEAD
  (cli/main.py hunk predates the 1.2.5/1.2.6 console-pin releases), so
  install.py's DESIGNED fallback copied the kit's canonical files/ —
  all byte-identical. The three vtl kit files/ that "differ" from the
  applied state differ by CRLF line endings ONLY
  (diff --strip-trailing-cr = 0). USC-TIMIT aliases + 3-pass drawing
  live OUTSIDE the patch (in scripts/render_ema_videos.py), per the
  kit's instruction; pytest re-run 57/57 both sides, kit
  check_anchor_quality.py PASS.
- **Coincident coils + chroma 4:2:0**: when two tongue coils share a
  position at a sampled QC frame the covered color may drop below the
  20-px threshold — document as exception (011 covtl f365 in the first
  run), don't chase it in the renderer.
- **Rendering cost** (2 CPUs): ~30–140 s per video at 100 fps / scale 2
  (frame count driven by the covtl durations, up to ~540 frames), ~50
  videos ≈ 40–60 min with 2 workers; extraction (material-point tracker)
  is ~25–60 s per tract and dominates tdx/diagnostics.
- **Diagnostics scripts writing one shared JSON from two concurrent
  `--side` processes clobber each other** — one output file per side.
- Sandbox: backgrounded jobs survive only while the turn runs; the
  previous session's ema_build/ was lost to a sandbox recycle — persist
  everything under the campaign dossier immediately, keep scripts under
  `/home/z/my-project/scripts/` (this file's generators are the
  recoverable artifact).


## Real USC-TIMIT modality (3rd)

- **HF edge-block gotcha**: huggingface.co answers 429 to EVERYTHING from
  this sandbox (API, resolve, git clone, hf-mirror) — an edge-level block,
  not a quota. The SPARC inversion needs microsoft/wavlm-large (1.26 GB) +
  the 110 KB linear pkl from the hub; without them, blocks 2-5 fell back to
  the repo's own MFCC audio-DTW (wrapvideo parameters). Block 001_005 needs
  NO download: the repo ships its SPARC outputs as tests/fixtures.
- **A naive full-block audio DTW freezes whole sentences** (it spends a
  sentence's MRI frames on the EMA silences, then has nothing left: 1
  distinct MRI frame for a 1.6 s sentence) **and per-sentence DTWs freeze
  stretches of up to 0.95 s** (their free endpoints hold one MRI frame
  through a stretch — the EMA dots keep moving, only the background
  freezes, so coil-only QC does not catch it). The working design: ONE
  DTW per block on the SPEECH-CONTINUOUS streams (the validated -32 dB
  gate finds exactly 5 clean clusters on BOTH recordings; concatenate
  the clusters + 200 ms pads, silences excluded — never rendered),
  densified like ctw_ref_to_tar, then blended 60/40 with the
  sentence-anchor piecewise-linear map and projected onto slope
  [0.2, 4.0] — the MRI always advances, worst frozen stretch 0.06 s
  (= the SPARC-CTW reference block). QC the paths with a plateau
  metric (longest stretch where the MRI index advances < 0.1 frame per
  20 ms), never with frame counts alone.
- **The EMA-session wavs have equipment transients 30 dB above the silence
  floor** — a fixed -40 dB gate finds ONE cluster covering the whole block;
  a 100 ms median of the RMS envelope first, then -32 dB, then merge
  < 0.40 s (a 0.28 s intra-sentence pause exists in block 006_010) and
  keep >= 0.30 s (drops the 0.09 s "why" false start at the end of block
  001_005 — sentence 006 starts again in the next block).
- **The repo flagship can be run offline** on block 001_005 by pre-placing
  the fixture SPARC outputs at its cache paths (outputs_dir trick) — used
  to validate this render's projection: all 6 coils within 1.1 px.
- **MRI panel recipe**: calibrated on the 600-px panel; the render scales
  it 1.4x to an 840 panel inside the 960x840 canvas (offset 60,0) — dot
  canvas px = 60 + 1.4*recipe_px. Labels need a white stroke on the dark
  MRI (only style deviation from the synthetic edition).
- **Real-speaker phonetics**: corr(TDx,F2) mean +0.36 — but TDy
  +0.44 / TDr -0.51 beat TDx on the
  real F1; report all three modalities side by side, do not tune.
- torchaudio from PyPI is CUDA-built and fails to import (libcudart) —
  reinstall from the pytorch CPU wheel index; tslearn>=4.3 in the tools'
  requirements.txt does not exist (0.10 works for ctw_path).
