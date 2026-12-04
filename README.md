# VTL-pipeline vs COVTL-pipeline — English synthesis comparison repository

This repository gathers the **comparison campaigns** between the
two articulatory synthesis chains of F. Berthommier, both driven by the same
**JD3 reference speaker** (VocalTractLab). The TIMIT-25 campaign is carried as
a **three-modality comparison**: the two simulated engines and the **real
USC-TIMIT speaker F1** (rtMRI + measured EMA) speaking the same prompts:

| Campaign | Corpus | Engines compared | Entry page |
|---|---|---|---|
| **v2 — natural pace + expressive prosody** | 20 US English sentences | `vtl-pipeline` (VocalTractLab **2.3**) vs `covtl-pipeline` (COVTL model, VocalTractLab **2.4**), each at its own natural pace | [`comparison.html`](comparison.html) — self-contained edition: [`comparison_embedded.html`](comparison_embedded.html) |
| **Öhman-75 — mirror comparison with F2 trace** | 75 VCV logatomes (5 V1 × 3 stops /b, d, g/ × 5 V2) after Öhman (1966) | the same two engines on identical SAMPA inputs and identical requested gesture durations | [`ohman75/comparison75_en_embedded.html`](ohman75/comparison75_en_embedded.html) (self-contained) |
| **TIMIT-25 — four-modality comparison** | 25 TIMIT prompts (matched pairs, natural pace + expressive prosody) | the same two engines, the **real USC-TIMIT speaker F1** (rtMRI + six **measured** EMA coils), and the **TT2-inverted tract re-synthesized with VTL** — four panels per sentence, F2 and **TDx tracks** on all modalities | [`timit25/comparison_usctimit.html`](timit25/comparison_usctimit.html) — self-contained edition (three modalities): [`timit25/comparison_embedded_usctimit.html`](timit25/comparison_embedded_usctimit.html) |

Every HTML page in the repository is the **US English edition** and opens
offline in any browser — no server, no external dependency. Start with the
[showcase](https://fberthommier.github.io/covtl-vtl-comparison/showcase.html)
(`showcase.html`, 435 KB): the **articulatory four-modality comparison** — videos,
F2 and TDx tracks, each panel from its own tract — of ten sentences.

## Quick access — all comparison pages (direct pointers)

**Rendered view: every page below is served as a live web page by GitHub Pages
at `https://fberthommier.github.io/covtl-vtl-comparison/<path>`** — click the
first link of each row.

### ⭐ Showcase — the articulatory results at a glance (click to view)

[**TT2 neural synthesis — exhibit (10 sentences, articulatory tracks only)**]
(https://fberthommier.github.io/covtl-vtl-comparison/showcase.html) — [open the rendered exhibit](https://fberthommier.github.io/covtl-vtl-comparison/showcase.html) · [download the file](showcase.html) (143 KB, self-contained).

Ten TIMIT sentences, four panels each — **VTL / COVTL / real USC-TIMIT F1 /
TT2-inverted tract re-synthesized with VTL** — a pure **articulatory** comparison:
every panel shows **its own tract's video, its own F2 track and its own TDx track**
(the TT2 panel displays the TT2-inverted tract's own simulation: its F2, its wav and
its TDx). Nothing is cross-contrasted between a neural sound and a physical video —
the comparison cannot be biased toward (or against) the neural approach. Reduced
from the four-modality campaign page down to a single-paragraph presentation; the
full campaigns are in the table below and the 25-sentence self-contained sound
page remains available as a zip (row 3).

---
 On github.com itself, opening an HTML file always
shows its **source code** (GitHub never renders HTML); use the Pages link, or
download the file. Heavy self-contained editions (40–87 MB) load slowly on
first open; the relative-path editions are the fast entry points.

| # | Page | Rendered (GitHub Pages) | File in this repository | Size |
|---|---|---|---|---|
| 0 | ⭐ **Showcase — unbiased articulatory four-modality comparison (10 sentences)** | [rendered](https://fberthommier.github.io/covtl-vtl-comparison/showcase.html) | [`showcase.html`](showcase.html) | 435 KB |
| 1 | **TIMIT-25 four-modality — VTL / COVTL / real / TT2-inverted** (entry page) | [rendered](https://fberthommier.github.io/covtl-vtl-comparison/timit25/comparison_usctimit.html) | [`timit25/comparison_usctimit.html`](timit25/comparison_usctimit.html) | 582 KB |
| 2 | TIMIT-25 self-contained, three modalities (150 media inline) | [rendered](https://fberthommier.github.io/covtl-vtl-comparison/timit25/comparison_embedded_usctimit.html) (heavy) | [`timit25/comparison_embedded_usctimit.html`](timit25/comparison_embedded_usctimit.html) | 87 MB |
| 3 | TIMIT-25 self-contained, **four modalities** (200 media; download + unzip) | — (zip) | [`timit25/comparison_embedded_usctimit_4modality.zip`](timit25/comparison_embedded_usctimit_4modality.zip) ([zip direct](https://fberthommier.github.io/covtl-vtl-comparison/timit25/comparison_embedded_usctimit_4modality.zip)) | 84 MB |
| 4 | TIMIT-25 EMA edition (coil overlays + TDx) | [rendered](https://fberthommier.github.io/covtl-vtl-comparison/timit25/comparison_ema.html) | [`timit25/comparison_ema.html`](timit25/comparison_ema.html) | 380 KB |
| 5 | TIMIT-25 EMA edition, self-contained | [rendered](https://fberthommier.github.io/covtl-vtl-comparison/timit25/comparison_embedded_ema.html) (heavy) | [`timit25/comparison_embedded_ema.html`](timit25/comparison_embedded_ema.html) | 71 MB |
| 6 | TIMIT-25 binary edition (VTL vs COVTL) | [rendered](https://fberthommier.github.io/covtl-vtl-comparison/timit25/comparison.html) | [`timit25/comparison.html`](timit25/comparison.html) | 232 KB |
| 7 | TIMIT-25 binary edition, self-contained | [rendered](https://fberthommier.github.io/covtl-vtl-comparison/timit25/comparison_embedded.html) (heavy) | [`timit25/comparison_embedded.html`](timit25/comparison_embedded.html) | 40 MB |
| 8 | **Öhman-75 mirror comparison** (75 VCV logatomes) | [rendered](https://fberthommier.github.io/covtl-vtl-comparison/ohman75/comparison75_en_embedded.html) (heavy) | [`ohman75/comparison75_en_embedded.html`](ohman75/comparison75_en_embedded.html) | 22 MB |
| 9 | Öhman-75 VTL library index | [rendered](https://fberthommier.github.io/covtl-vtl-comparison/ohman75/vtl75_library/index.html) | [`ohman75/vtl75_library/index.html`](ohman75/vtl75_library/index.html) | 27 KB |
| 10 | Öhman-75 COVTL library index | [rendered](https://fberthommier.github.io/covtl-vtl-comparison/ohman75/ohman75_library/index.html) | [`ohman75/ohman75_library/index.html`](ohman75/ohman75_library/index.html) | 33 KB |
| 11 | **Extended Öhman 9-vowel libraries** (243 cards each, full data) | [rendered covtl](https://fberthommier.github.io/covtl-vtl-comparison/ohman75/extended_9v_libraries/covtl_library/index.html) · [rendered vtl](https://fberthommier.github.io/covtl-vtl-comparison/ohman75/extended_9v_libraries/vtl_library/index.html) | [`covtl_library/index.html`](ohman75/extended_9v_libraries/covtl_library/index.html) · [`vtl_library/index.html`](ohman75/extended_9v_libraries/vtl_library/index.html) | 68 KB each |
| 12 | Extended 9-vowel presentations (package copies) | [rendered covtl](https://fberthommier.github.io/covtl-vtl-comparison/ohman75/locus9v_linear_reproducibility/presentation/bibliotheque_ohman9v_index_en.html) · [rendered vtl](https://fberthommier.github.io/covtl-vtl-comparison/ohman75/locus9v_linear_reproducibility/presentation/bibliotheque_vtl9v_index_en.html) | [`presentation/bibliotheque_ohman9v_index_en.html`](ohman75/locus9v_linear_reproducibility/presentation/bibliotheque_ohman9v_index_en.html) · [`..._vtl9v_index_en.html`](ohman75/locus9v_linear_reproducibility/presentation/bibliotheque_vtl9v_index_en.html) | 68 KB each |
| 13 | **TT2 neural sound comparison** (the three tract sets vs the real speaker) | [rendered](https://fberthommier.github.io/covtl-vtl-comparison/timit25/tt2_synth/comparison.html) (12 MB) | [`timit25/tt2_synth/comparison.html`](timit25/tt2_synth/comparison.html) | 12 MB |
| 14 | Campaign v2 (20 sentences, natural pace) | [rendered](https://fberthommier.github.io/covtl-vtl-comparison/comparison.html) | [`comparison.html`](comparison.html) / self-contained: [`comparison_embedded.html`](comparison_embedded.html) ([rendered](https://fberthommier.github.io/covtl-vtl-comparison/comparison_embedded.html), heavy) | 179 KB / 27 MB |

Campaign data: [`campaign_data.json`](campaign_data.json) (v2),
[`ohman75/data/`](ohman75/data/) (Öhman-75 analysis),
[`timit25/campaign_data.json`](timit25/campaign_data.json) (TIMIT-25).
Methods and results: [`ARCHITECTURE.md`](ARCHITECTURE.md),
[`docs/ohman75_vtl_vs_covtl.pdf`](docs/ohman75_vtl_vs_covtl.pdf) (Öhman-75 report),
[`docs/timit25_realignment/`](docs/timit25_realignment/) (TIMIT-25 real-modality
methods, realignment annex and reproduction evidence),
[`docs/tt2_vtl/tt2_vtl_pipeline_doc.pdf`](docs/tt2_vtl/tt2_vtl_pipeline_doc.pdf)
(the fourth-frame TT2→VTL pipeline document) and
[`docs/tt2_synth/tt2-synth-timit25-documentation.pdf`](docs/tt2_synth/tt2-synth-timit25-documentation.pdf)
(the TT2 neural sound-campaign documentation).
External tooling: [`dependencies/`](dependencies/README.md).

---

## 1. The two engines

| | Pipeline | Engine | Chain |
|---|---|---|---|
| A | [`vtl-pipeline` 0.1.0](https://github.com/FBerthommier/vtl-pipeline) | VocalTractLab **2.3** (ctypes `libVocalTractLabApi.so`) | text → CMUdict ARPAbet → SAMPA → `.seg` (fixed intrinsic phone durations) → `.ges` gestural score → tract sequence → WAV + MP4 |
| B | [`covtl-pipeline` / covtl-synth 1.2.4](https://github.com/FBerthommier/covtl-pipeline) | Berthommier **COVTL** model → VocalTractLab **2.4** (`vocaltractlab-cython`) | text → CMUdict g2p → syllabified engine SAMPA → **polar (rho, theta) targets** + structural coarticulation → 400 Hz `.tract` → WAV + MP4 |

**JD3 is the same speaker on both sides — verified byte for byte**
(SHA-256 `e1e592da…8a503`, 91,067 bytes): the copy `vtl-pipeline` loads at
runtime, the two copies shipped in `covtl-pipeline`, and the
`resources/JD3.speaker` of the `vocaltractlab-cython` 0.0.13 wheel. What
differs is the engine driving the same anatomy, and the glottal-source coding
(full table in [`comparison.html`](comparison.html)).

---

## 2. Campaign v2 — natural pace + expressive prosody (20 sentences)

Twenty US English sentences, each synthesized twice from the **same text**,
**each engine at its own natural pace**. Nothing is tuned, equalized or
padded: the two natural speaking rates are compared as they are.

- **What changed vs v1.** Version 1 synchronized the two engines by tuning
  COVTL's `tcons`/`tvoy` toward the VTL duration, which compressed COVTL's
  gestures to about half of their default values. In this v2 the COVTL corpus
  was **resynthesized from scratch without any synchronization**: engine-default
  gesture timing (`tcons` 100 ms / `tvoy` 80 ms, untuned) with the package's
  **expressive prosody** enabled (`--expressive`: syntactic breathing groups
  with 130 ms breath pauses, and a sculpted F0 contour — declination, block
  re-attacks, pitch accents, nuclear fall — that touches only the glottis F0
  column and pause durations). The VTL side uses the original, unpadded
  stage-A outputs of each sentence.
- **Results (natural pace).** Total audio: VTL **37.0 s**, COVTL **71.6 s**
  (mean ratio **×1.96**; sentence ratios ×1.57 to ×2.57). Expressive prosody:
  **13/20** sentences received breath pauses at syntactic boundaries; mean F0
  dynamics **1.59 semitones**. Prosody is articulator-neutral by design: it
  modifies only the glottis F0 column and the pause durations, never the
  tract — so the sagittal videos still show pure articulation differences.
- **F2 trajectories.** 40 strips (one per sentence per side) LPC-tracked from
  the campaign WAVs (order 12 on a 16 kHz resampling, 25 ms Hamming window,
  10 ms hop, roots with bandwidth ≤ 600 Hz, nearest-admissible-candidate
  continuity within 500 Hz, 5-frame median with a 600 Hz deviation gate,
  30 ms gap fill, Savitzky-Golay 9/2). Every frame under −45 dB of its
  sentence peak is **removed** — silent periods are left as gaps, because the
  formant estimates a tracker would produce there (leading/trailing silence,
  the COVTL 130 ms breath pauses) are meaningless and unstable. Full 10 ms
  traces, durations, SAMPA and prosody metrics in
  [`campaign_data.json`](campaign_data.json).
- **The 20 sentences** cover varied English phonetics (stops, fricatives,
  affricates, nasals, liquids, glides, long vowels, diphthongs, clusters) while
  staying fully inside CMUdict coverage for both pipelines' g2p. Sentence 01 is
  the reference demo sentence of both repositories' READMEs.

**Reading the pages.** [`comparison.html`](comparison.html) shows, for each
sentence, the two MP4s side by side; **"Play both from start"** starts both
videos at the same instant and then lets each run at its own pace (the live
*pace gap* readout shows the divergence — there is deliberately no drift
enforcement, because the divergence is the measurement). Audio-only A/B
players, both engines' transcripts and the per-sentence prosody metrics
(breath pauses, F0 sigma in semitones, pitch accents) are included. Under each
video, an **F2 trajectory strip** plots the second formant measured from the
very WAV the video plays, with its own cursor following its player;
**silent periods are left as gaps** — so the two sides' coarticulation
policies can be read directly against each other, sentence by sentence.

[`comparison_embedded.html`](comparison_embedded.html) is the same page as one
self-contained file with all 80 media files inlined (~27 MB).

---

## 3. Öhman-75 — mirror comparison with F2 trace (75 logatomes)

The 75 V1CV2 items of Öhman's (1966) corpus — **5 vowels × 3 stops × 5
vowels** — were synthesized twice with the same speaker JD3 and **identical
inputs and requested gesture durations** (V1 175 ms / closure 75 ms / V2
175 ms, 50 ms end silences):

- **vtl-pipeline** side: `write_seg_file(seg, [v1, c, v2], [0.175, 0.075, 0.175])`
  → `segment_to_gestural_score` → `gestural_to_tract` → `tract_to_audio` →
  `render_video_from_files(…, fps=25)` — 75/75 items realized.
- **covtl-pipeline** side: `vtl-synth run "abi" --phonetic --label a_b_i
  --tvoy 175 --tcons 75 -o ohman75_library/` — 75/75 items realized,
  no failure.

**Main measured outcome.** COVTL speaks every item in **1.078 s** against
**0.611 s** for VTL (engine margins on identical gestures): a constant
**×1.76** ratio, +466 ms per item, i.e. 45.8 s vs 80.8 s of total audio.
The vowel targets themselves are stable across the occlusion: per vowel, the
F2 measured in V1 and V2 agree within ~40 Hz on the COVTL side, and the mean
ΔF2 excursion (F2max−F2min) is 725 Hz (VTL) / 604 Hz (COVTL).

**Entry page — [`ohman75/comparison75_en_embedded.html`](ohman75/comparison75_en_embedded.html)
(self-contained, ~22 MB).** Each of the 75 cards places the VTL realization on
the left (blue) and the COVTL realization on the right (orange): vocal-tract
video, A/B audio, **silence-masked spectrogram with F1–F3 (LPC) tracks and the
fitted F2 S-curve overlaid**, and the occlusion window (75 ms) marked. The F2
tracks keep their own guard: the unstable estimates during silent periods are
removed, and the corridor guard rejects LPC artifacts (release bursts, voicing
tails of rounded vowels). A summary table above the item list gives the
per-item durations, F2 anchors and S-fit classes; the *F2 summary* figure
closes the campaign section. The library indexes
[`ohman75/vtl75_library/index.html`](ohman75/vtl75_library/index.html)
and [`ohman75/ohman75_library/index.html`](ohman75/ohman75_library/index.html)
give per-item cards (audio, spectrogram, vocal-tract video, polar targets),
filterable by stop.

### Öhman-75 folder layout

```
ohman75/
├── comparison75_en_embedded.html   # the coupled page (VTL left / COVTL right, self-contained)
├── vtl75_library/             # the 75 mirror VTL items
│   ├── wav/  *.wav                 # 44.1 kHz audio
│   ├── tract/ *.tract              # VTL tract sequences (engine output)
│   ├── seg/   *.seg *.ges          # requested .seg + gestural scores
│   ├── videos/ *.mp4               # vocal-tract animations (25 fps)
│   ├── spectro/ *_sim.png          # spectrograms + F1-F3 trajectories (300 dpi)
│   ├── formants/ *_F123.csv        # LPC trajectories (16 kHz, 10 ms step)
│   ├── superposition/ *_sup.png    # simulation × original slots (originals/ pending)
│   ├── originals/                  # Öhman (1966) digitizations (pending)
│   ├── index.html                  # library index (US English)
│   └── manifest.json               # campaign, targets, per-item metrics
├── ohman75_library/           # the 75 COVTL items (same structure, plus
│   │                               #   the polar targets in the manifest)
├── data/                           # analysis deliverables (see below)
│   ├── comparison75.json           # per-item metrics, both engines
│   └── f2_s_fits_2x75.json/.csv    # the 150 F2 S-fits (class, R2, T10-90)
├── figures/
│   ├── fig4_comparison_en.png      # F2 summary: vowel targets, stop excursions
│   ├── fig5_f2_s_fits_en.png       # S-curve fits on representative items
│   └── fig7_f2_trajectories_en.png # the 75 F2 trajectories per engine
├── extended_9v_libraries/          # FULL delivered data of the extended corpus:
│   │                               #   covtl_library/ + vtl_library/ (243 wav +
│   │                               #   243 English spectrograms + manifest + EN
│   │                               #   index page each) — see its README.md
└── locus9v_linear_reproducibility/ # DELIVERED package: linear locus equations of
                                    #   the EXTENDED nine-vowel corpus (2×243 VCV) —
                                    #   docs (2 PDFs + LaTeX), data, reproduction code,
                                    #   US-English library presentations (see below)
```

### Öhman-75 analysis data

- **`comparison75.json`** — per-item metrics: requested/actual durations,
  constant ×1.76 ratio, F1/F2/F3 anchors at V1 and V2 (medians over the stable
  plateau windows), ΔF2 excursions, polar targets (ρ, θ), and the delivered
  F2 S-fit summary of each side.
- **`f2_s_fits_2x75.json` / `.csv`** — the 150 F2 S-fits (75 items × 2
  engines) exactly as displayed by the page: model class (*logistic S*,
  *Gompertz S*, *linear*, *flat (V1=V2)*, *undetermined*, *undet. (n.o.)*),
  R² and the T10–90 transition duration. An item whose V1/V2 anchors differ by
  less than 100 Hz is classified *flat (V1=V2)*; *undet. (n.o.)* marks items
  whose S shape is not observable at the occlusion (voicing bar).

### Locus equations — the delivered nine-vowel package (replaces the 75-item computation)

**The five-vowel locus-equation computation of this repository is
retracted and was removed.** The earlier reporting stage claimed an
S-shaped (sigmoidal) locus equation for the pooled /g/, whose asymptotes
were read as the two velar loci — the external analysis showed that
equation **does not exist** (reporting hallucination, retracted in full).
The locus relation is **linear** throughout this corpus, in two regimes
for /g/: a front half-line **gp** (front vowels) and a back half-line
**gv** (back vowels).

The locus analysis is now substantiated **only** by the delivered
reproducibility package
[`ohman75/locus9v_linear_reproducibility/`](ohman75/locus9v_linear_reproducibility/README.md)
(extended Öhman corpus, **9 vowels × 3 stops × 9 = 243 VCV per chain, 2 × 243
items**), which contains:

- **Reports (US English + LaTeX sources)** —
  [`docs/Locus_Equations_Linear_2026-12-03.pdf`](ohman75/locus9v_linear_reproducibility/docs/Locus_Equations_Linear_2026-12-03.pdf)
  (linear LEs, /g/ modeled by two half-lines, corrected Figure 1) and
  [`docs/Nine_Vowels_Advantages_2026-12-03.pdf`](ohman75/locus9v_linear_reproducibility/docs/Nine_Vowels_Advantages_2026-12-03.pdf)
  (what extending 5 → 9 vowels buys for locus analysis).
- **Data** — `locus_equations_2x243_points.csv` (the primary per-item
  measurements), `locus_equations_2x243.json/.csv` (the 60 linear fits:
  2 chains × {F2, F3} × 3 Δt × 5 groups; the retracted `fits_S` section
  removed), and the five-vowel reference files kept only for the
  before/after comparison of the vowels report.
- **Reproduction code** — the full chain in order: synthesis of the 243
  items per chain (`campaign_run_9v.py`, `mirror_run_9v.py`),
  post-processing, `locus_equations_2x243.py`, and the figure generators
  that **recompute and cross-check every fitted coefficient against the
  JSON before drawing**.
- **US-English library presentations** — the two 243-card index pages and
  manifests (`presentation/`).

**Full delivered data.** The complete synthesis libraries of the extended
corpus are shipped in the repository at
[`ohman75/extended_9v_libraries/`](ohman75/extended_9v_libraries/README.md) —
`covtl_library/` and `vtl_library/`, each with **243 wav files, 243 English
spectrograms, its manifest and its US-English index page** (the two 243-card
presentations also stand in `locus9v_linear_reproducibility/presentation/`).
The first-pass 2 × 75 spectrograms of the Öhman-75 libraries
(`vtl75_library/spectro/`, `ohman75_library/spectro/`) have been replaced by
their **US-English re-renders** (same file names, same folders) — the
original renders had French axis labels; regenerate them with
`locus9v_linear_reproducibility/code/render_spectro_en_75.py`.
Reproduction is validated end-to-end: `locus_equations_2x75.py` re-run from
the repository's libraries reproduces the delivered five-vowel reference
files **exactly** (151 points rows, 60 fits, 77 guard rejections), and
`fig1_le_grid_linear.py` re-verifies all 24 fits of the nine-vowel JSON.

See the package [`README.md`](ohman75/locus9v_linear_reproducibility/README.md)
for the full retraction statement and reproduction protocol.

### Reproducing the Öhman-75 analysis

```bash
# per-item metrics (joins the two manifests + delivered fit summaries)
python scripts/comparison75.py

# the 150 F2 S-fit summaries, extracted from the coupled page
python scripts/f2_s_fits_2x75.py            # (add --refit for a documented
                                            #  approximate re-fit from the CSVs)

# analysis figures (fig5 + fig7; fig4 is the page figure, kept as delivered)
python scripts/make_figures_en.py

# locus equations: run the delivered package's own reproduction chain
#   (synthesis -> postprocess -> locus -> figures), see
#   ohman75/locus9v_linear_reproducibility/README.md
```

See [`ARCHITECTURE.md`](ARCHITECTURE.md) for the end-to-end processing flow,
[`docs/ohman75_vtl_vs_covtl.pdf`](docs/ohman75_vtl_vs_covtl.pdf) for the full
methods-and-results report, and [`LICENSES.md`](LICENSES.md) /
[`NOTICE.md`](NOTICE.md) for licensing and citation conditions.

---

## 3bis. TIMIT-25 — four-modality comparison: VTL / COVTL / real USC-TIMIT / TT2-inverted (25 prompts)

The [`timit25/`](timit25/README.md) folder carries the **complete TIMIT-25
campaign** (25 TIMIT prompts, matched pairs, natural pace + expressive
prosody, same JD3 speaker on the simulated sides) in **three editions** over
the same 25 sentences and the same measurements:

- **Binary comparison** — [`timit25/comparison.html`](timit25/comparison.html)
  and its self-contained edition
  [`timit25/comparison_embedded.html`](timit25/comparison_embedded.html)
  (~40 MB, all 100 media inlined): VTL vs COVTL videos, A/B audio, F2 strips.
- **EMA edition** — [`timit25/comparison_ema.html`](timit25/comparison_ema.html)
  and [`timit25/comparison_embedded_ema.html`](timit25/comparison_embedded_ema.html)
  (~71 MB, 50 coil videos + 50 WAVs inlined): the six **simulated-EMA coil
  dots** (USC-TIMIT naming — TD, TB, TT, UL, LL, JT) overlaid on both videos
  at 100 fps, plus the **TDx track** (tongue-dorsum x, cm) under each F2
  strip, built with the exact F2 protocol (identical silence gate and
  smoothing — silent periods stay gaps). Render-only: no re-synthesis. Pixel
  QC **49/50** videos; **speaker A/B test (JD3)**: identical EMA tracks with
  either JD3 copy (max |Δ| = **0.0000 cm**); corr(TDx, F2) mean **+0.25**,
  up to **+0.84** (VTL on the /i/-fronted 001). Full report:
  [`timit25/ema_build/report/report.md`](timit25/ema_build/report/report.md).
- **Real modality + fourth frame** —
  [`timit25/comparison_usctimit.html`](timit25/comparison_usctimit.html):
  the **four-modality page**. Each of the 25 cards shows **four panels** —
  **VTL (blue) / COVTL (orange) / real USC-TIMIT (green) / TT2-inverted tract
  re-synthesized with VTL (tt2)** — each with its video, audio, F2 strip and
  TDx track (200 canvas traces). The committed self-contained edition
  [`timit25/comparison_embedded_usctimit.html`](timit25/comparison_embedded_usctimit.html)
  (~87 MB, 150 media) stays the **three-modality** one (December 2): the
  four-modality self-contained edition (118 MB, 200 media) exceeds GitHub's
  100 MB per-file limit and is delivered outside the repository.

**The real modality.** Speaker **F1** of the **USC-TIMIT** corpus
(Narayanan et al. 2014) — the corpus this campaign's sensor naming follows —
speaking the **same 25 TIMIT prompts** (rtMRI video + six **measured** EMA
coils projected by the calibrated recipe). **50.1 s of real speech** (25
sentences, mean 2.01 s). Real **corr(TDx, F2) = +0.36** mean — and the real
data adds the punchline: on the real speaker, F2 follows the dorsum
**height** (mean corr **+0.44**) and radial distance (**−0.51**) at least as
well as its x (+0.36); the three panels of each card make the difference
visible sentence by sentence.

**Real protocol, in summary.** The two recording sessions are realigned per
**block of 5 sentences, before cutting**: block 001_005 (reference) by
**SPARC-based CTW** (absorbs an inter-session drift of **+34 frames
(+0.68 s)**, 12-channel mean **|r| = 0.76**); blocks 006_010–021_025 by the
audio **MFCC-DTW** (wrapvideo parameters), block-level and plateau-free. The
**MRI video is warped onto the EMA timeline** (the measured EMA and its
audio stay native). Sentences are then cut with a spike-proof gate
(100 ms-median RMS, **−32 dB**) validated against the corpus `.trans`:
**5/5** sentences found, boundaries within **±100 ms**; inter-sentence
silences reduced to 100/150 ms margins.

**QC of the real edition.** **25/25** real videos pass the 6/6-coil pixel
detection on 3 sampled frames each (projection verified against the tools'
composite renderer: **all six coils within 1.1 px**). Full campaign report,
segmentation/CTW QC and documented projection limits:
[`timit25/usctimit_build/report/report.md`](timit25/usctimit_build/report/report.md).

**The fourth frame (TT2-inverted).** The TensorTract2 neural inversion of the
same real audio (`speech_to_motor(msrs_type='vtl')`) produced **one 441 Hz
`.tract` per sentence** (kept in `timit25/tract/tt2/`), re-synthesized **with
VTL (vocaltractlab-cython, VTL 2.4 + JD3) at the tract's true 441 Hz frame
clock** — durations 50.22 s vs 50.15 s real (×1.001 mean); corr(TDx, F2)
**+0.15** mean; pixel QC 21/25 strict 6/6-coil PASS (4 documented
anchor-coincidence cases, `timit25/tt2_build/report/`). The three non-real
panels share the inversion's articulatory estimate — every difference between
them is an engine difference, never an inversion difference. The direct
**TT2-neural comparison was abandoned as not comparable**; only the
VTL-replayed tracts are shipped. The full pipeline is documented in
[`docs/tt2_vtl/tt2_vtl_pipeline_doc.pdf`](docs/tt2_vtl/tt2_vtl_pipeline_doc.pdf)
(US English; LaTeX source and figures alongside).

**TT2 neural sound comparison** — the same three tract sets are also
rendered by the **TT2 neural engine** (`motor_to_speech`: Conformer +
HiFi-GAN + TitaNet, conditioned on each side's physical-twin voice): 75
syntheses vs the real speaker, an audio-only four-panel page with F2 and
TDx tracks — [`timit25/tt2_synth/comparison.html`](timit25/tt2_synth/comparison.html)
(self-contained, ~12 MB; tract duration fixes the neural wav duration:
covtl ×2.05 / vtl ×1.09 / tt2 ×0.98 vs real). Documented in
[`docs/tt2_synth/tt2-synth-timit25-documentation.pdf`](docs/tt2_synth/tt2-synth-timit25-documentation.pdf)
(with LaTeX source); see also
[`timit25/tt2_synth/README.md`](timit25/tt2_synth/README.md).

---

## 3ter. Tooling — external repositories (pinned submodules)

The EMA edition and the real modality were produced with two external tool
repositories. They are **pinned as git submodules** under
[`dependencies/`](dependencies/README.md) — not vendored as source copies,
each keeping its own license — together with the realignment patch and the
pinned upstream commit:

| Repository (submodule) | Side | License | What it provided |
|---|---|---|---|
| [`FBerthommier/vtl-patch-ema`](https://github.com/FBerthommier/vtl-patch-ema) | simulation (EMA edition) | GPL-3.0-or-later (GIPSA-Lab) | material-point coil tracking on the kept `.tract` files, 100 fps coil-overlay rendering, the TDx protocol, `check_anchor_quality.py` |
| [`FBerthommier/usctimit-articulatory-tools`](https://github.com/FBerthommier/usctimit-articulatory-tools) | real (USC-TIMIT edition) | MIT | SPARC/CTW inter-session realignment, block-level video re-timing (audio MFCC-DTW, wrapvideo parameters), calibrated EMA→MRI projection, composite renderer |

The real-side submodule is pinned at commit `a0ce7ba` with the TIMIT-25
campaign layer applied via
[`dependencies/usctimit_realignment_timit25.patch`](dependencies/usctimit_realignment_timit25.patch)
(4 new files, no upstream modification). Clone with submodules and apply as
documented in [`dependencies/README.md`](dependencies/README.md):

```bash
git clone --recurse-submodules <this-repository>
# real-side patch (pinned commit a0ce7ba):
git apply dependencies/usctimit_realignment_timit25.patch
```

Upstream of the real-side tools: the Berkeley Speech-Articulatory-Coding
group — SPARC, Cho et al., with Microsoft's WavLM-large encoder;
co-registration reference Kim, Lammert, Ghosh & Narayanan 2014, JASA 135(2)
EL115.

Call them through their own CLIs: on the simulation side, `tract-to-ema` /
`tract-to-ema-video` plus `check_anchor_quality.py` on the kept `.tract`
files; on the real side, the SPARC/CTW pipeline, the EMA→MRI projection and
the composite renderer, as documented in each repository's README.

---

## 4. Campaign v2 folder layout

```
vtl_vs_covtl_campaign/
├── comparison.html            # the natural-pace comparison page (media in assets/)
├── comparison_embedded.html   # the same page, self-contained (all 80 media inline)
├── campaign_data.json         # every measurement (durations, SAMPA, breath pauses, F0, F2 traces)
├── README.md                  # this file
├── ARCHITECTURE.md            # final tree + end-to-end processing flow
├── LICENSE / LICENSES.md / NOTICE.md
├── docs/                      # LaTeX + PDF methods-and-results reports
│   ├── timit25_realignment/   # TIMIT-25 real modality: methods report, realignment
│   │                          #   annex (PDF), reproduction evidence (JSON/txt)
│   ├── tt2_vtl/               # TIMIT-25 fourth frame: the TT2→VTL pipeline
│   │                          #   document (PDF + LaTeX source + figures)
│   └── tt2_synth/               # TIMIT-25 sound campaign: TT2 neural synthesis
│                              #   technical documentation (PDF + LaTeX + figures)
├── scripts/                   # analysis pipeline of the Öhman-75 corpus
├── dependencies/              # pinned external tooling (git submodules) + the
│                              #   realignment patch (see section 3ter)
├── assets/
│   ├── vtl/    <id>.wav + <id>.mp4    # ORIGINAL VTL stage-A outputs (natural pace)
│   └── covtl/  <id>.wav + <id>.mp4    # COVTL natural timing + expressive prosody
├── tract/                     # the kept .tract dossier (source of the MP4s)
│   ├── vtl/    <id>_tract_sequence.txt
│   └── covtl/  <id>.tract
├── ohman75/                   # the Öhman-75 corpus (see section 3)
└── timit25/                   # the TIMIT-25 campaign — four-modality comparison
                               #   (see section 3bis): three pages + three self-contained
                               #   editions, campaign_data.json, assets/ (wav+mp4), tract/
                               #   (vtl/covtl/tt2), ema_build/ (EMA edition),
                               #   usctimit_build/ (real USC-TIMIT), tt2_build/ (fourth
                               #   frame), tt2_synth/ (TT2 neural sound comparison);
                               #   tooling pinned as submodules (see section 3ter)
```

### Reproducing campaign v2

```bash
# A - vtl-pipeline (audio + intermediates, per sentence; original natural outputs)
vtl-pipeline text-to-wav "<sentence>" --output-dir out_vtl --name <id>

# B - covtl-pipeline (NATURAL timing, no tuning) + expressive prosody
vtl-synth run -l en --expressive --no-video --label <id> "<sentence>" -o out_covtl

# MP4s from the kept .tract files (25 fps, natural durations)
vtl-pipeline wav-to-mp4 tract/vtl/<id>_tract_sequence.txt <wav> --fps 25 --width 720 --height 540
vtl-synth tract-to-mp4 tract/covtl/<id>.tract <wav> --fps 25 --scale 2

# F2 trajectories from the WAVs (LPC tracking, silence-gated) -> campaign_data.json
# (LPC protocol: order 12 on a 16 kHz resampling, 25 ms Hamming window, 10 ms hop,
#  roots with bandwidth <= 600 Hz, nearest-admissible continuity within 500 Hz,
#  5-frame median with a 600 Hz deviation gate, 30 ms gap fill, Savitzky-Golay 9/2;
#  every frame under -45 dB of the sentence peak is removed)
```

The `.tract` dossier is the campaign's articulatory record: the VTL files are
the native VocalTractLab tract sequences written by the vtl-pipeline chain;
the COVTL files are the engine's 400 Hz state sequences (30 parameters per
frame). The MP4s were rendered **from these files** with each pipeline's own
`tract-to-mp4` stage — no padding, no equalization.

---

## 5. Credits & license

- **Peter Birkholz** & the VocalTractLab team (TU Dresden,
  vocaltractlab.de) — VocalTractLab **2.3** (left side, via
  `libVocalTractLabApi.so`) and **2.4** (right side, via
  `vocaltractlab-cython`), the geometric glottis model, the C API and the
  `JD3.speaker` definition. GPL-3.0.
- **Konstantin Sering** (Universität Tübingen) — create_vtl_corpus: the
  seg→ges→tract→wav chain, the bundled VTL 2.3 binary and the
  `phone_attributes` table. GPL-3.0.
- **Paul Krug** — vocaltractlab-cython 0.0.13: the Cython binding of the VTL
  2.4 API used for every COVTL-side synthesis. GPL-3.0.
- **CMU Pronouncing Dictionary** — English g2p data (© 1993-2015 Carnegie
  Mellon University, BSD-2-Clause; python package `cmudict` 1.1.3).
- **ffmpeg** — MP4 encoding (covtl: bundled GPL builds via imageio-ffmpeg;
  vtl: system ffmpeg).
- **Frédéric Berthommier** — vtl-pipeline (the harness concentrating the
  realizations above for homogeneous comparison) and covtl-pipeline with the
  COVTL model ("A mathematical model of the vowel space", arXiv:2111.00868;
  arXiv:2307.02299; JEP 2024; Interspeech 2025, hal-05233039).

- **EMA coil-simulation patch** — Frédéric Berthommier, GIPSA-Lab —
  [`FBerthommier/vtl-patch-ema`](https://github.com/FBerthommier/vtl-patch-ema)
  (material-point tracking v3.2, coil-overlay rendering, TDx protocol).
  GPL-3.0-or-later. **External tooling, pinned as the git submodule**
  [`dependencies/vtl-patch-ema`](dependencies/README.md) (see section 3ter).
- **[`FBerthommier/usctimit-articulatory-tools`](https://github.com/FBerthommier/usctimit-articulatory-tools)**
  (MIT) — Frédéric Berthommier: the SPARC/CTW inter-session realignment, the
  block-level video re-timing, the calibrated EMA→MRI projection and the
  composite renderer of the real modality. **External tooling, pinned as
  the git submodule** [`dependencies/usctimit-articulatory-tools`](dependencies/README.md)
  (commit `a0ce7ba` + realignment patch). Upstream: SPARC — Cho et al. (Berkeley
  Speech Group) + Microsoft WavLM-large; co-registration reference: Kim,
  Lammert, Ghosh & Narayanan (2014), JASA 135(2) EL115.
- **TensorTract2 (TT2)** — Krug, Wagner, Birkholz & Sering (ESSV 2026): the
  neural articulatory inversion (`speech_to_motor`) behind the fourth frame
  of the TIMIT-25 page (`timit25/tract/tt2/`, re-synthesized with VTL 2.4 +
  JD3).
- **USC-TIMIT** — Narayanan et al. (2014), *Journal of the Acoustical Society
  of America*, 136(4), 1787–1801, doi:10.1121/1.4894181: the rtMRI + EMA
  corpus, speaker F1, 25 sentences = the campaign's prompts. The corpus is
  **not distributed** with the tools nor by this repository; only the derived
  renders of the 25 processed sentences are delivered, per the corpus terms.
  Sensor naming (TD/TB/TT/UL/LL/JT): Byun & Rose, USC Speech and Interacting
  Systems Lab (SAIL).
- **TIMIT** (Garofolo, Lamel, Fisher, Fiscus, Pallett, Dahlgren & Zue, 1993;
  Linguistic Data Consortium) — source of the 25 sentence prompts.

Academic use: cite Birkholz, VocalTractLab 2.3 (2017) & the 2.4 user manual
(2025); Krug, Wagner, Birkholz & Sering, TensorTract3 (ESSV 2026); Sering,
PAULE PhD thesis (2023); the Berthommier COVTL papers above; the corpus
paper **Öhman, S. E. G. (1966). Coarticulation in VCV utterances:
spectrographic measurements. JASA 39(1), 151-168** for the Öhman-75 corpus;
**Narayanan et al. (2014)** for USC-TIMIT; and **Garofolo et al. (1993)**
for the TIMIT prompts.
Full terms in [`LICENSE`](LICENSE) (code and documentation,
**GPL-3.0-or-later**), [`LICENSES.md`](LICENSES.md) (data, CC BY 4.0, with
the USC-TIMIT special notice for the derived real renders) and
[`NOTICE.md`](NOTICE.md) (third-party components and citation conditions).

Generated November 29-30, 2026 — v2 natural pace + expressive prosody, and
Öhman-75 mirror comparison with F2 trace (US English editions).
TIMIT-25 extended to the four-modality comparison (real USC-TIMIT speaker
F1) on December 2, 2026; EMA patch kit moved out of the repository to
[`FBerthommier/vtl-patch-ema`](https://github.com/FBerthommier/vtl-patch-ema),
pinned back as a git submodule under `dependencies/` (December 2, 2026,
GitHub preparation).
