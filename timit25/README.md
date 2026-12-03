# VTL-pipeline vs COVTL-pipeline — TIMIT-25 synthesis comparison campaign
## 25 TIMIT prompts — matched pairs, natural pace + expressive prosody (no synchronization)

Twenty-five TIMIT sentence prompts, each synthesized twice from the **same
text** with the **same JD3 reference speaker**, **each engine at its own
natural pace** — one matched pair per sentence, numbered **001–025**:

| | Pipeline | Engine | Chain |
|---|---|---|---|
| A | [`vtl-pipeline` 0.1.0](https://github.com/FBerthommier/vtl-pipeline) | VocalTractLab **2.3** (ctypes `libVocalTractLabApi.so`) | text → CMUdict ARPAbet → SAMPA → `.seg` (fixed intrinsic phone durations) → `.ges` gestural score → tract sequence → WAV + MP4 |
| B | [`covtl-pipeline` / covtl-synth 1.2.4](https://github.com/FBerthommier/covtl-pipeline) | Berthommier **COVTL** model → VocalTractLab **2.4** (`vocaltractlab-cython`) | text → CMUdict g2p → syllabified engine SAMPA → polar (rho, theta) targets + structural coarticulation → 400 Hz `.tract` → WAV + MP4 |

**The campaign series.** v1 synchronized the two engines by tuning COVTL's
`tcons`/`tvoy` toward the VTL duration; v2 removed every constraint (natural
pace + expressive prosody, 20 sentences). This **TIMIT-25** campaign applies
the same unconstrained v2 protocol to a new prompt set: 25 sentences drawn
from the **TIMIT corpus** — the phonetically compact prompts that concentrate
liquids, glides, laterals and vowel contrasts. The COVTL side runs with
engine-default gesture timing (`tcons` 100 ms / `tvoy` 80 ms, untuned) and
the package's **expressive prosody** (`--expressive`: syntactic breathing
groups with 130 ms breath pauses, and a sculpted F0 contour — declination,
block re-attacks, pitch accents, nuclear fall — that touches only the glottis
F0 column and pause durations). The VTL side uses its natural fixed intrinsic
durations. Nothing is tuned, equalized or padded: the two natural speaking
rates are compared as they are. Prompt 001 — "This was easy for us." — is the
TIMIT near-twin of the reference demo sentence of both repositories' READMEs.

Open **`comparison.html`** — the natural-pace matched-pair comparison page
(US English): each sentence shows the two MP4s side by side; **"Play both
from start"** starts both videos at the same instant and then lets each run
at its own pace (the live *pace gap* readout shows the divergence — there is
deliberately no drift enforcement, because the divergence is the
measurement). Audio-only A/B players, both engines' transcripts, and the
per-sentence prosody metrics (breath pauses, F0 sigma in semitones, pitch
accents) are included. Under each video, an **F2 trajectory strip** plots the
second formant measured from the very WAV the video plays (LPC tracking,
10 ms hop) with its own cursor following its player; **silent periods are
left as gaps** — the unstable estimates a tracker would produce there
(leading/trailing silence, the COVTL 130 ms breath pauses) are removed — so
the two sides' coarticulation policies can be read directly against each
other, sentence by sentence. **`comparison_embedded.html`** is the same page
as one self-contained file with all 100 media files inlined
(~40 MB).

## EMA overlays and the TDx track

Open **`comparison_ema.html`** — or **`comparison_embedded_ema.html`**, the
same page as one self-contained file with all 50 coil videos and 50 WAVs
inlined — the TIMIT-25 page extended with **simulated EMA**. Both videos of
every sentence carry the **six EMA coil dots** in the **USC-TIMIT naming**
(**TD** tongue dorsum, **TB** blade, **TT** tip, **UL** upper lip, **LL**
lower lip, **JT** jaw), and under each F2 strip a new **EMA TDx track** —
the tongue-dorsum x coordinate in cm, +x forward — built with the exact F2
protocol so the two strips read directly against each other.

- **Render-only.** The EMA coil-simulation patch (v3.2, GIPSA-Lab) never
  touches the synthesis engines: the coil overlays and the TDx track are
  computed **from the kept `tract/` dossier** (audited 50/50 readable and
  extractable — the EMA recalculation audit PDF, patch-ema repository) —
  **no re-synthesis**. Material-point tracking: coils glued to the
  articulator outlines — max step <= 0.14 cm per 400 Hz frame, zero
  anatomical-layer changes, 46/50 files strict PASS (4 marginal
  repeatability overshoots, diagnosed and bounded).
- **Coil videos at 100 fps.** Every 4th 400 Hz tract frame gets its own
  video frame (no interpolation — the 25 fps campaign videos made the coil
  motion look choppy); the dots are drawn in three passes (all white rings,
  then all colored dots, then all labels) so no coil's contrast ring can
  erase a neighbouring coil's dot; audio is muxed from the campaign WAVs
  (same durations). Pixel QC: 49/50 videos pass the
  6/6-coil detection on 3 sampled frames (10/50/90 %) each — verdicts in
  `ema_build/report/qc_pixels.json`.
- **TDx protocol (F2-homogeneous).** Coil T3 (dorsum) x from the same
  tracked trajectories; every 4th frame (100 Hz) linearly interpolated
  onto the F2 10 ms grid; **silence gate identical to `track_f2.py`** —
  re-derived with the campaign code and verified against the stored F2
  masks (frame count and silent fraction match on all 50 sides at
  4-decimal rounding); smoothing identical to the F2 cleanup (5-frame
  centered median, Savitzky-Golay 9/2 on runs >= 9 frames, endpoints raw),
  gaps kept as gaps. Read it against the F2 strip: **high F2 = front
  vowel = advanced (larger) TDx; low F2 = back vowel = retracted
  (smaller) TDx; gaps = the same silent periods** (leading/trailing
  silence, the COVTL 130 ms breath pauses).
- **corr(TDx, F2)** is reported per side in every TDx caption (Pearson r
  over the frames where both tracks are defined): mean **+0.25**,
  |r| >= 0.6 on **6/50** tracks. The correlation is deliberately not
  hidden: a single dorsum coordinate cannot encode everything F2 encodes
  (the front cavity also depends on dorsum height and lip rounding), the
  VTL side reaches +0.84 on the /i/-fronted 001 while sentences dominated
  by lip rounding, /l/-/r/ constriction or jaw-driven vowels legitimately
  decorrelate the two, and the COVTL side — whose structural
  coarticulation keeps the dorsum in permanent S-shaped transitions —
  correlates weakly on most sentences. The per-sentence table, the
  twelve-coordinate coil diagnostics (corr(F2, each coil x/y)) and the
  speaker A/B test are in `ema_build/report/`.
- **Speaker.** The EMA work reads the kept tracts through the
  vocaltractlab-cython 0.0.17 wheel, whose JD3 resource is the EMA kit's
  audited copy (92,938 bytes): measured on sentences 001 + 003, both
  sides, all six coils, it produces **identical EMA tracks** to the
  campaign's own JD3 (max |delta| = 0.0000 cm — same anatomy, different
  file formatting; `ema_build/report/speaker_ab_test.json`).

The EMA edition files: `comparison_ema.html`,
`comparison_embedded_ema.html`, and the `ema_build/` dossier
(`videos_ema/` — 50 coil-overlay MP4s at 100 fps; `ema_tracks/tdx.json` —
the 50 TDx tracks + correlations; `report/` — render log, pixel QC,
speaker A/B, the campaign report and the project memory).

## Real USC-TIMIT modality

Open **`comparison_usctimit.html`** — or
**`comparison_embedded_usctimit.html`** (self-contained, all 150 media
inlined) — the campaign page extended to **three modalities per sentence**:
the two simulated engines and **one real human recording** — speaker **F1**
of the **USC-TIMIT** corpus (Narayanan et al. 2014), the corpus this
campaign's sensor naming follows, speaking the **same 25 TIMIT prompts**
(ids 001–025; confirmed against the corpus `.trans` of block 001_005).

- **MRI + measured EMA per sentence.** rtMRI video (68×68 @ 25 Hz) with the
  six **measured** coils (TT/TB/TD/UL/LL/JAW @ 100.08 Hz) projected by the
  calibrated plot2irm recipe + head registration; same video format as the
  50 simulated ones (960×840, 100 fps, three-pass dots, USC-TIMIT labels).
  Pixel-verified against the tools' own composite renderer: **all six
  coils within 1.1 px**.
- **Block-level realignment, then cut** (as the corpus asks): the two
  recording sessions (EMA / MRI) are aligned per block of 5 sentences
  **before** cutting — SPARC articulatory estimates + CTW on block 001_005
  (reproduces the tools README's documented +34-frame end offset, |r| 0.76);
  blocks 2–5 by the repository's own audio MFCC-DTW (wrapvideo parameters),
  restructured to be **block-level and plateau-free**: one DTW per block on
  the speech-continuous streams (the validated −32 dB gate finds exactly 5
  sentence clusters on both recordings; the inter-sentence silences — never
  rendered — are excluded), blended with the sentence-anchor linear map and
  projected onto slope ≥ 0.2 so the MRI always advances (a first
  per-sentence attempt left frozen MRI stretches up to 0.95 s on ten
  sentences — redone; the block-level variant holds the worst frozen
  stretch at 0.06 s, the level of the SPARC-CTW block; the HF hub — needed
  for the WavLM weights — stayed hard-blocked 429 the whole session, and the
  per-block method is recorded in `usctimit_build/report/`).
  The MRI video is warped onto the EMA timeline; the measured EMA and its
  audio stay native. Sentences are then cut on the EMA timeline with a
  spike-proof gate (100 ms-median RMS, −32 dB), validated on the block's
  `.trans` (5/5 sentences, boundaries within ±100 ms) — **inter-sentence
  silences reduced** to 100/150 ms margins; 50.1 s of real
  speech in total.
- **Real F2 / TDx, same protocol.** F2 from the cut EMA-session audio (the
  campaign's own LPC tracker); TDx = the measured tongue-dorsum x on the
  exact 10 ms grid, gate and smoothing of the simulated sides. **Real
  corr(TDx, F2) = +0.36 mean** (|r| ≥ 0.6 on 5/25) — and the real
  data adds the punchline: on the real speaker, F2 follows the dorsum
  **height** (mean corr +0.44) and radial distance (−0.51) at least as well
  as its x (+0.36) — the three panels of each card make the difference
  visible sentence by sentence.
- **Pixel QC**: 25/25 real videos pass 6/6-coil
  detection on 3 sampled frames each + labels + motion
  (`usctimit_build/report/qc_pixels_usctimit.json`); the full campaign
  report, the segmentation/CTW QC and the known limits (the projection
  audit of the tools) are in `usctimit_build/report/report.md`.

## Results (natural pace)

- Total audio: VTL **55.4 s**, COVTL **103.6 s**
  — COVTL with default gestures + prosody speaks at **x1.89** the
  VTL pace on average (sentence ratios x1.60 to x2.26;
  mean duration difference +1928 ms per sentence).
- Expressive prosody: **19/25** sentences received breath pauses at
  syntactic boundaries; mean F0 dynamics **1.44 semitones** (std
  of the sculpted contour), with per-sentence pitch-accent counts in
  `campaign_data.json`.
- Prosody is articulator-neutral by design: it modifies only the glottis F0
  column and the pause durations, never the tract — so the sagittal videos
  still show pure articulation differences.
- F2 trajectories: 50 strips (one per sentence per side) LPC-tracked
  from the campaign WAVs — order 12 on a 16 kHz resampling, 25 ms Hamming
  window, 10 ms hop, roots with bandwidth <= 600 Hz,
  nearest-admissible-candidate continuity within 500 Hz, 5-frame median with
  a 600 Hz deviation gate, 30 ms gap fill, Savitzky-Golay 9/2. Every frame
  under -45 dB of its sentence peak is **removed** (silent periods — where a
  formant estimate is meaningless and unstable). Per-sentence F2 min/max,
  voiced fraction and the full 10 ms traces are in `campaign_data.json`.

## The 25 TIMIT sentences

The prompts are the 25 TIMIT sentences listed in the request (Garofolo et
al. 1993, LDC): phonetically compact material with liquids and laterals
("lively", "alfalfa", "millionaires", "a roll of wire lay near the wall"),
high vowels and diphthongs ("bright sunshine shimmers", "fleece"), and
rhythmically varied structures. Both pipelines' g2p chains cover every word
(verified before synthesis). Full list, transcripts, durations and prosody
metrics in `campaign_data.json` and on the page.

## Folder layout

```
vtl_vs_covtl_timit25/
├── comparison.html            # the matched-pair comparison page (media in assets/)
├── comparison_embedded.html   # the same page, self-contained (all 100 media inline, ~40 MB)
├── comparison_ema.html        # EMA edition: six-coil overlay videos + F2 + TDx tracks
├── comparison_embedded_ema.html  # the EMA edition, self-contained (50 coil videos + 50 WAVs inline)
├── campaign_data.json         # every measurement (durations, SAMPA, breath pauses, F0 reports, F2 trajectories)
├── README.md                  # this file
├── assets/
│   ├── vtl/    <id>.wav + <id>.mp4    # VTL natural fixed intrinsic durations (ids 001–025)
│   └── covtl/  <id>.wav + <id>.mp4    # COVTL natural timing + expressive prosody (ids 001–025)
├── tract/                     # the kept .tract dossier, numbered sentence by sentence (001–025)
│   ├── vtl/    <id>_tract_sequence.txt   # VTL 2.3 tract sequences (engine output)
│   └── covtl/  <id>.tract                # COVTL 400 Hz tract files (natural + prosody)
└── ema_build/                 # the EMA edition additions (render-only, tracts untouched)
    ├── videos_ema/{vtl,covtl}/ <id>.mp4   # 50 EMA coil-overlay videos (100 fps, USC-TIMIT labels)
    ├── ema_tracks/tdx.json                # the 50 TDx tracks + per-side corr(TDx, F2)
    └── report/                            # render log, pixel QC, speaker A/B, report, project memory
```

The `.tract` dossier is the campaign's articulatory record, numbered sentence
by sentence: the VTL files are the native VocalTractLab tract sequences
written by the vtl-pipeline chain; the COVTL files are the engine's 400 Hz
state sequences (30 parameters per frame). The MP4s were rendered **from
these files** with each pipeline's own `tract-to-mp4` stage — no padding, no
equalization.

## Reproducing

```bash
# A — vtl-pipeline (audio + intermediates, per sentence; natural outputs)
vtl-pipeline text-to-wav "<sentence>" --output-dir out_vtl --name <id>

# B — covtl-pipeline (NATURAL timing, no tuning) + expressive prosody
vtl-synth run -l en --expressive --no-video --label <id> "<sentence>" -o out_covtl

# MP4s from the kept .tract files (25 fps, natural durations)
vtl-pipeline wav-to-mp4 tract/vtl/<id>_tract_sequence.txt <wav> --fps 25 --width 720 --height 540
vtl-synth tract-to-mp4 tract/covtl/<id>.tract <wav> --fps 25 --scale 2

# prosody metrics of a .tract (F0 sigma in semitones, pitch accents, ...)
python scripts/f0_report.py tract/covtl/<id>.tract

# F2 trajectories from the WAVs (LPC tracking, silence-gated) -> campaign_data.json
#   track_f2.py ships with the comparison repository (scripts/)
python /path/to/vtl-vs-covtl-comparisons/scripts/track_f2.py .
```

### Tooling — external repositories

The EMA edition and the real modality were produced with two external tool
repositories, **used by reference and not vendored here** — install them by
cloning, then call their CLIs as documented in each repository:

```bash
# simulation side: material-point coil tracking, 100 fps overlays, TDx,
#   check_anchor_quality.py — run on the kept tract/ files
git clone https://github.com/FBerthommier/vtl-patch-ema

# real side: SPARC/CTW inter-session realignment, block-level video re-timing
#   (MFCC-DTW), calibrated EMA->MRI projection, composite renderer
git clone https://github.com/FBerthommier/usctimit-articulatory-tools
```

This folder contains only the resulting data, pages and reports; the EMA
patch and the articulatory tools live exclusively in their own repositories.

## The speaker and the glottal source

**JD3 is the same speaker on both sides — verified byte for byte.** All four
copies are identical (the copy vtl-pipeline loads at runtime, the two copies
shipped in covtl-pipeline (`vtl_binaries` + registry), and the
`resources/JD3.speaker` of the vocaltractlab-cython 0.0.13 wheel). What
differs is the engine driving the same anatomy: **VTL 2.3**
(create_vtl_corpus's `libVocalTractLabApi.so`) on the vtl-pipeline side,
**VTL 2.4** (via Krug's binding) on the covtl side.

The two chains also **code the glottal source differently** (measured on
this dossier's tract files; full table on `comparison.html`):

| | vtl-pipeline (VTL 2.3) | covtl-pipeline (VTL 2.4) |
|---|---|---|
| coding | symbolic glottal-shape gestures + F0 in semitones + lung pressure (dPa), engine-interpolated | 11 glottis columns per 400 Hz frame, numeric JD3 presets + E(t) envelope + prosody F0 in Hz |
| F0 | fixed template 90.5–120.4 Hz on every sentence | sculpted per sentence, 78–129 Hz (≈ 5.0–8.6 st span) |
| voicing | rel_amp ≈ 0 ↔ 1 (≈ 91% states voiced) | graded envelope, peaks up to 1.5, ≈ 35% frames > 0.5 |
| f0_flutter / aspiration | 25 / −10 on every frame | 0 / 0 — never coded |
| pressure | one 8,000 dPa plateau per utterance | per-vowel effort up to ≈ 13,000 dPa |

Same on both sides: the geometric-glottis parametrization (11 params), lag
1.222, double_pulsing ≈ 0.047–0.054. These coding differences are the likely
origin of the perceived voicing difference.

## Credits & license

- **Peter Birkholz** & the VocalTractLab team (TU Dresden,
  vocaltractlab.de) — VocalTractLab **2.3** (left side, via
  `libVocalTractLabApi.so`) and **2.4** (right side, via
  `vocaltractlab-cython`), the geometric glottis model, the C API and the
  `JD3.speaker` definition. GPL-3.0.
- **Konstantin Sering** (Universität Tübingen) — create_vtl_corpus: the
  seg→ges→tract→wav chain, the bundled VTL 2.3 binary and the
  `phone_attributes` table. GPL-3.0.
- **Paul Krug** — vocaltractlab-cython 0.0.13: the Cython binding of the
  VTL 2.4 API used for every COVTL-side synthesis (the EMA edition reads
  the kept tracts through the 0.0.17 wheel, whose kit-restored JD3
  resource was measured to produce identical EMA tracks). GPL-3.0.
- **USC-TIMIT sensor naming** (TD/TB/TT/UL/LL/JT) — Byun & Rose, USC Speech
  and Interacting Systems Lab (SAIL), USC-TIMIT EMA corpus naming
  convention.
- **EMA coil-simulation patch** (material-point tracking v3.2, coil-overlay
  rendering, TDx protocol) — Frédéric Berthommier, GIPSA-Lab —
  [vtl-patch-ema](https://github.com/FBerthommier/vtl-patch-ema).
  GPL-3.0-or-later. External tooling: not redistributed in this folder —
  clone it from its own repository.
- **CMU Pronouncing Dictionary** — English g2p data (© 1993–2015 Carnegie
  Mellon University, BSD-2-Clause; python package `cmudict` 1.1.3).
- **TIMIT** (Garofolo, Lamel, Fisher, Fiscus, Pallett, Dahlgren & Zue,
  1993; Linguistic Data Consortium) — source of the 25 sentence prompts.
- **ffmpeg** — MP4 encoding (covtl: bundled GPL builds via imageio-ffmpeg;
  vtl: system ffmpeg).
- **Frédéric Berthommier** — vtl-pipeline (the harness concentrating the
  realizations above for homogeneous comparison) and covtl-pipeline with the
  COVTL model ("A mathematical model of the vowel space", arXiv:2111.00868;
  arXiv:2307.02299; JEP 2024; Interspeech 2025, hal-05233039).
- Academic use: cite Birkholz, VocalTractLab 2.3 (2017) & the 2.4 user
  manual (2025); Krug, Wagner, Birkholz & Sering, TensorTract3 (ESSV 2026);
  Sering, PAULE PhD thesis (2023); the Berthommier COVTL papers above;
  Garofolo et al. (1993) for the TIMIT prompts.

- **USC-TIMIT** — Narayanan et al. (2014), JASA 136(4) 1787–1801
  (doi:10.1121/1.4894181): the rtMRI + EMA corpus, speaker F1, 25
  sentences = the campaign's prompts. The corpus is not distributed with
  the tools; only the sentence blocks provided as input were processed.
- **Frédéric Berthommier** —
  [usctimit-articulatory-tools](https://github.com/FBerthommier/usctimit-articulatory-tools)
  (MIT): the SPARC/CTW inter-session realignment, the video re-timing, the
  calibrated EMA→MRI projection and the composite renderer this page
  reproduces; SPARC — Cho et al. (Berkeley Speech Group, MIT) + Microsoft's
  WavLM-large encoder; co-registration reference: Kim, Lammert, Ghosh &
  Narayanan (2014), JASA 135(2) EL115.
- **TensorTract2 (TT2)** — Paul Krug et al.: the neural articulatory
  inversion (`speech_to_motor`, msrs_type='vtl') that produced the fourth
  frame's tract set from the real USC-TIMIT audio; the tracts are
  re-synthesized with VocalTractLab 2.4 + JD3 in this folder. Cite Krug,
  Wagner, Birkholz & Sering (TensorTract2/3, ESSV 2026).
- Both pipelines are GPL-3.0-or-later; this comparison campaign is
  distributed under the same terms.

Generated December 1, 2026 (TIMIT-25, matched pairs, natural pace +
expressive prosody, F2 trajectories). EMA edition added December 1, 2026
(six USC-TIMIT coil overlays at 100 fps + F2-homogeneous TDx tracks —
render-only, engines and kept tracts untouched). Third modality added December 2, 2026 (real USC-TIMIT F1: MRI + measured EMA, CTW realigned per block then cut with silences reduced, real F2/TDx — comparison_usctimit.html).

## The fourth frame — the TT2-inverted tract through VTL (December 3, 2026)

`comparison_usctimit.html` now carries **four panels per sentence**: the two
text-driven engines (VTL 2.3, COVTL/VTL 2.4), the real USC-TIMIT reference,
and a **fourth frame** built from the TensorTract2 inversion of the same real
audio (`speech_to_motor(msrs_type='vtl')`, campaign *tt2_inversion_usctimit25*):
the ONE 441 Hz `.tract` per sentence (19 supra-glottal + 11 glottal parameters,
kept in `tract/tt2/`) is re-synthesized **with VTL in the same conditions as
the campaign's previous simulations with the patch-EMA** — vocaltractlab-cython
(VTL 2.4) + the JD3 speaker, 44.1 kHz 16-bit PCM — **at the tract's true
441 Hz frame clock** (100 audio samples per tract frame; the engine's default
110-sample state clock of 400.9 Hz would stretch it by ×1.10). The coil-overlay
videos, F2 and TDx follow the exact campaign protocols (v2 material-point
tracker, three-pass dots at every 4th tract frame = 110 fps; LPC F2; the shared
silence gate and smoothing), so all four TDx strips of a sentence read on one
shared cm scale. The three non-real panels share the inversion's articulatory
estimate: every audible and visible difference between them is an engine
difference, never an inversion difference.

- **Durations**: 50.22 s over the 25 sentences vs 50.15 s of real speech after
  silence reduction (mean ratio ×1.001, range ×0.998–×1.005 — the physical
  rendering keeps the inversion's timing).
- **corr(TDx, F2)**: mean +0.15 (|r| ≥ 0.6 on 3/25) — between the VTL (+0.44)
  and COVTL (+0.06) text-driven sides.
- **Pixel QC**: 21/25 videos strict 6/6-coil PASS × 3 sampled frames; 4 videos
  with documented anchor-coincidence cases on the inverted tracts (adjacent
  material-point anchors collapse onto the same contour point — on sentence 010
  the TB/TD anchors coincide on 156/205 frames; each missing coil passes at its
  other sampled frames) — `tt2_build/report/qc_pixels_tt2vtl.json`.
- **Files**: `tt2_build/audio/` (25 WAVs), `tt2_build/videos_tt2vtl/` (25 MP4s),
  `tt2_build/ema_tracks/tdx_tt2vtl.json` (F2 + TDx + corr + durations),
  `tt2_build/report/` (pixel + campaign QC), `tract/tt2/` (the kept tract set).
  The self-contained edition of the four-modality page (118 MB, 200 media
  files inlined) exceeds GitHub's 100 MB per-file limit as raw HTML; it is
  committed as the **ZIP archive**
  [`comparison_embedded_usctimit_4modality.zip`](comparison_embedded_usctimit_4modality.zip)
  (84 MB — download and unzip, then open the HTML inside; the archive holds
  the same 118 MB page). The committed unpacked self-contained edition
  [`comparison_embedded_usctimit.html`](comparison_embedded_usctimit.html)
  stays the three-modality one (December 2, ~87 MB).
- **Browser QA (headless)**: 25 cards × 4 panels, 100 videos + 100 audios all
  loading, 200/200 canvases painted, no horizontal overflow at 375 px, no
  console errors.
- **Pipeline document**: the whole TT2→VTL integration is documented in
  [`../docs/tt2_vtl/tt2_vtl_pipeline_doc.pdf`](../docs/tt2_vtl/tt2_vtl_pipeline_doc.pdf)
  (US English; LaTeX source and figures alongside).

Fourth frame added December 3, 2026 (TT2-inverted tract set re-synthesized
with VTL 2.4 + JD3 at the tract's true 441 Hz clock, patch-EMA coil videos,
F2/TDx on the shared protocols — comparison_usctimit.html, four modalities).
