# Architecture

Final tree of the repository (delivered, final versions only) and the
end-to-end processing flow of both campaigns. US English edition.

---

## 1. Final tree

```
vtl_vs_covtl_campaign/
├── README.md                        # repository overview: all campaigns, usage, credits
├── showcase.html                   # exhibit: unbiased articulatory comparison,
│                                    #   10 sentences x 4 modalities (VTL / COVTL /
│                                    #   real / TT2→VTL), each panel with its OWN
│                                    #   video + F2 + TDx (435 KB, reduced from
│                                    #   timit25/comparison_usctimit.html)
├── ARCHITECTURE.md                  # this file
├── LICENSE                          # MIT - repository code
├── LICENSES.md                      # data licensing (CC BY 4.0) and reuse terms
├── NOTICE.md                        # third-party components and citation conditions
│
├── comparison.html                  # [campaign v2] natural-pace comparison page (media in assets/)
├── comparison_embedded.html         # [campaign v2] same page, self-contained (~27 MB)
├── campaign_data.json               # [campaign v2] all measurements (durations, SAMPA,
│                                    #   breath pauses, F0 reports, 10 ms F2 traces)
├── assets/
│   ├── vtl/    <id>.wav + <id>.mp4  # original VTL stage-A outputs (natural pace)
│   └── covtl/  <id>.wav + <id>.mp4  # COVTL natural timing + expressive prosody
├── tract/
│   ├── vtl/    <id>_tract_sequence.txt   # VTL 2.3 tract sequences (engine output)
│   └── covtl/  <id>.tract               # COVTL 400 Hz state sequences (30 params/frame)
│
├── docs/
│   ├── ohman75_vtl_vs_covtl.tex     # LaTeX source of the methods-and-results report
│   ├── ohman75_vtl_vs_covtl.pdf     # compiled report (US English)
│   ├── timit25_realignment/         # TIMIT-25 real modality: methods report,
│   │                                #   realignment annex, reproduction evidence
│   ├── tt2_vtl/                     # TIMIT-25 fourth frame: TT2→VTL pipeline
│   │                                #   document (PDF + LaTeX source + figures)
│   └── tt2_synth/                   # TIMIT-25 sound campaign: TT2 neural synthesis
│                                    #   technical documentation (PDF + LaTeX + figures)
│
├── scripts/                         # analysis pipeline of the Öhman-75 corpus
│   ├── ohman75_library.py           # shared library: corpus, protocol constants,
│   │                                #   loaders, guards, LE protocol helpers
│   ├── comparison75.py              # builds ohman75/data/comparison75.json
│   ├── f2_s_fits_2x75.py            # builds f2_s_fits_2x75.json/.csv
│   └── make_figures_en.py           # builds ohman75/figures/ fig5 + fig7 (English)
│
└── ohman75/
    ├── comparison75_en_embedded.html  # [Öhman-75] the coupled page: 75 cards,
    │                                  #   VTL left / COVTL right, self-contained (~22 MB)
    ├── vtl75_library/            # the 75 mirror VTL items (see breakdown below)
    ├── ohman75_library/          # the 75 COVTL items
    ├── data/                          # analysis deliverables
    │   ├── comparison75.json
    │   └── f2_s_fits_2x75.json / .csv
    ├── figures/
    │   ├── fig4_comparison_en.png     # F2 summary (page figure, as delivered)
    │   ├── fig5_f2_s_fits_en.png
    │   └── fig7_f2_trajectories_en.png
    ├── extended_9v_libraries/           # [delivered data] FULL extended-corpus libraries
    │   ├── covtl_library/               #   243 wav + 243 EN spectrograms + manifest +
    │   │                                #   US-English index page (covtl chain)
    │   ├── vtl_library/                 #   same, VTL mirror chain
    │   └── README.md                    # bundle overview (renamed to English folders)
    └── locus9v_linear_reproducibility/  # [delivered package] linear locus equations
                                         #   of the EXTENDED 9-vowel corpus (2×243 VCV):
                                         #   docs/ (2 PDFs + LaTeX), data/ (points CSV,
                                         #   linear fits incl. the 5-vowel reference),
                                         #   code/ (reproduction chain), presentation/
                                         #   (US-English 243-card library pages + manifests);
                                         #   the five-vowel locus computation is retracted
                                         #   and removed from the repository scripts/data
│
└── timit25/                         # [TIMIT-25] the four-modality comparison campaign
    ├── comparison.html              # binary matched-pair page (media in assets/)
    ├── comparison_embedded.html     # the same page, self-contained (~40 MB, 100 media)
    ├── comparison_ema.html          # EMA edition (relative paths: assets/ + ema_build/)
    ├── comparison_embedded_ema.html # the EMA edition, self-contained (~71 MB)
    ├── comparison_usctimit.html     # the four-modality page: VTL / COVTL / real /
    │                                #   TT2-inverted per card (200 canvas traces)
    ├── comparison_embedded_usctimit.html  # self-contained, THREE modalities (~87 MB);
    │                                #   the four-modality edition (118 MB page) is
    │                                #   committed as comparison_embedded_usctimit_
    │                                #   4modality.zip (84 MB, below GitHub's 100 MB
    │                                #   file limit; unzip to open)
    ├── campaign_data.json           # all TIMIT-25 measurements (durations, SAMPA,
    │                                #   breath pauses, F0 reports, 10 ms F2 traces)
    ├── README.md                    # campaign overview, reading rules, tooling references
    ├── assets/
    │   ├── vtl/    <id>.wav + <id>.mp4   # VTL natural fixed intrinsic durations
    │   └── covtl/  <id>.wav + <id>.mp4   # COVTL natural timing + expressive prosody
    ├── tract/                       # the kept .tract dossier, source of the MP4s and
    │   │                            #   of the simulated EMA (ids 001-025)
    │   ├── vtl/    <id>_tract_sequence.txt   # VTL 2.3 tract sequences (engine output)
    │   ├── covtl/  <id>.tract                # COVTL 400 Hz tract files (30 params/frame)
    │   └── tt2/    <id>.tract                # TT2-inverted tracts (441 Hz, 19
    │                                         #   supra-glottal + 11 glottal params)
    ├── ema_build/                   # [EMA edition] additions (render-only, tracts untouched)
    │   ├── videos_ema/{vtl,covtl}/  # 50 coil-overlay MP4s (100 fps, USC-TIMIT labels)
    │   ├── ema_tracks/tdx.json      # 50 TDx tracks + corr(TDx, F2)
    │   └── report/                  # application report, pixel QC, speaker A/B,
    │                                #   coil diagnostics, render times, project memory
    ├── usctimit_build/              # [real modality] speaker F1, same 25 prompts
    │   ├── videos_usctimit/         # 25 rtMRI + measured-coil MP4s (100 fps composite)
    │   ├── audio/                   # 25 cut EMA-session WAVs (native real audio)
    │   ├── ema_tracks/tdx_usctimit.json  # 25 real TDx tracks + corr(TDx, F2)
    │   ├── segmentation.json        # the -32 dB gate segmentation (.trans-validated)
    │   └── report/                  # campaign report, pixel QC, per-block render meta
    ├── tt2_build/                   # [fourth frame] TT2-inverted tracts re-synthesized
    │   ├── audio/                   #   with VTL: 25 WAVs (44.1 kHz, 441 Hz frame clock)
    │   ├── videos_tt2vtl/           # 25 coil-overlay MP4s (110 fps, patch-EMA dots)
    │   ├── ema_tracks/tdx_tt2vtl.json    # F2 + TDx + corr + durations (25 sentences)
    │   └── report/                  # pixel QC (21/25 strict, 4 documented anchor
    │                                #   coincidences) + campaign QC
    └── tt2_synth/                    # [sound campaign] TT2 NEURAL synthesis of the three
        ├── synth/tt2_from_{covtl,vtl,tt2}/  # tract sets: 75 wav (16 kHz) + audio_real/
        │                                #   (25 real reference wav) + self-contained
        │                                #   comparison.html (12 MB) + campaign_data.json
        └── README.md                # campaign overview (US English)
```

External tooling (not part of the tree, not redistributed): the EMA edition
was produced with [`FBerthommier/vtl-patch-ema`](https://github.com/FBerthommier/vtl-patch-ema)
(GPL-3.0-or-later) and the real modality with
[`FBerthommier/usctimit-articulatory-tools`](https://github.com/FBerthommier/usctimit-articulatory-tools)
(MIT) — both cloned from GitHub and invoked through their own CLIs (see the
"Tooling — external repositories" section of `README.md`). This repository
holds only the resulting data, pages and documentation.

Each library (`vtl75_library/`, `ohman75_library/`) contains, for
its 75 items:

```
<engine>75_library/
├── wav/         <item>.wav            # 44.1 kHz audio (1.08 s covtl / 0.61 s vtl)
├── tract/       <item>.tract          # 400 Hz tract files (432 frames per item)
├── videos/      <item>.mp4            # vocal-tract animation, 25 fps
├── spectro/     <item>_sim.png        # spectrogram + F1-F3 trajectories (300 dpi)
├── formants/    <item>_F123.csv       # LPC trajectories: 16 kHz, 25 ms window,
│                                      #   10 ms step, order 16; silence-masked (NaN)
├── superposition/ <item>_sup.png      # simulation × original slots (originals pending)
├── originals/   <item>.png            # Öhman (1966) digitizations (pending)
├── seg/         <item>.seg / .ges     # [vtl only] requested .seg + gestural scores
├── index.html                         # library index (US English)
└── manifest.json                      # campaign, corpus, targets, per-item metrics
```

Version policy: **final versions only**. Drafts, intermediate variants and
French-language editions are excluded from the repository; all HTML pages are
the US English editions; the analysis data files are the delivered records
documented below.

---

## 2. Processing flow — Öhman-75 corpus

### 2.1 Synthesis (75 items × 2 engines, identical inputs)

```
SAMPA logatome {V1}{C}{V2}   (5 vowels × 3 voiced stops × 5 vowels)
requested durations: V1 175 ms · closure 75 ms · V2 175 ms · 50 ms silences
speaker: JD3 (identical on both sides, SHA-256 e1e592da...8a503)

[vtl side]  write_seg_file(seg, [v1, c, v2], [0.175, 0.075, 0.175])
            → segment_to_gestural_score        # .seg → .ges
            → gestural_to_tract                # .tract, 2.5 ms frames
            → tract_to_audio                   # .wav, 44.1 kHz
            → render_video_from_files(..., fps=25)
            (vtl-pipeline 0.1.0, VocalTractLab 2.3; 75/75 items)

[covtl side] vtl-synth run "abi" --phonetic --label a_b_i --tvoy 175 --tcons 75
             -o ohman75_library/
            (covtl-pipeline: COVTL polar targets (rho, theta) + structural
             coarticulation, vtl-synth 1.2.4 / covtl 1.2.6 on VTL 2.4;
             75/75 items, no failure)
```

Polar planning targets (COVTL): vowels a(1.0, 180°) e(1.0, 240°) i(1.0, 300°)
o(1.0, 120°) u(1.0, 60°); stops b(1.2, 60°) d(1.2, 258.75°) g = double target
palatal (1.1, 345°) / velar (1.2, 60°).

Outcome: constant durations per engine (VTL 0.611 s, COVTL 1.078 s — engine
margins on identical gestures), constant ×1.76 ratio, +466 ms per item
(45.8 s vs 80.8 s total audio).

### 2.2 Post-processing (per item, per engine)

```
.wav ──► LPC formant tracking ──► formants/<item>_F123.csv
         16 kHz resampling · 25 ms Hamming window · 10 ms step · order 16
         silence-masked: frames of silent periods are removed (NaN) — the
         unstable estimates a tracker would produce there are not kept

.wav ──► spectrogram + F1-F3 overlay ──► spectro/<item>_sim.png (300 dpi)
.tract ──► vocal-tract animation ──► videos/<item>.mp4 (25 fps)
per-item metrics (anchors, min/max, ΔF2, duration) ──► manifest.json
library index ──► index.html
```

### 2.3 Coupled page

```
both libraries + fit summaries ──► comparison75_en_embedded.html (v3)

per card: VTL video (left, blue) | COVTL video (right, orange)
          A/B audio · silence-masked spectrograms with F1-F3 (LPC) tracks
          fitted F2 S-curve overlaid · 75 ms occlusion window marked
          'F2 S-fit' banner: model class · R2 · T10-90 per side
          synchronized timeline (axis = the longer side), live drift readout
plus:     campaign presentation · speaker and engines · summary chips
          F2 summary figure (fig4) · 75-line summary table
          footer: references, credits, reproduction commands, deliverables
```

The delivered fit summaries follow the delivered protocol: an item whose V1/V2
anchors differ by less than 100 Hz is *flat (V1=V2)*; otherwise the retained
model (*logistic S*, *Gompertz S*, *linear*) is the best-fitting S-curve on
the corridor-guarded, silence-masked measurements; *undet. (n.o.)* marks items
whose S shape is not observable at the occlusion (voicing bar of the closure).
The generator script of the page (`make_comparison75_html_en.py`, v3) produced
the page as a delivered artifact; it is not part of the handover, and the page
is kept unmodified.

### 2.4 Analysis data (`ohman75/data/`)

| Script | Output | Content |
|---|---|---|
| `scripts/comparison75.py` | `comparison75.json` | per-item record: polar targets, requested/actual durations, ratio and gap, F1/F2/F3 anchors at V1/V2, F2 min/max, ΔF2, delivered S-fit summaries; campaign summary (totals, mean ΔF2 725/604 Hz) |
| `scripts/f2_s_fits_2x75.py` | `f2_s_fits_2x75.json` / `.csv` | the 150 delivered F2 S-fits (model, R², T10–90) extracted from the page banners, with anchors and occlusion centers; `--refit` adds a documented approximate re-fit from the formant CSVs |

**Provenance of the analysis data.** `comparison75.json` is a deterministic
join of the two delivery manifests and the page's fit banners (WAV-header
durations). `f2_s_fits_2x75` extracts the delivered summaries from the
page — the page is the generator's own output, so the analysis file cannot
diverge from it.

### 2.4bis Locus equations — delivered nine-vowel package (retraction of the 75-item computation)

The five-vowel locus-equation computation that this repository used to ship
(`scripts/locus_equations_2x75.py` + `ohman75/data/locus_equations_2x75.*` +
figures fig6/fig8/fig9) is **retracted and removed**: the external analysis
showed that the S-shaped (sigmoidal) locus equation claimed for the pooled
/g/ — whose asymptotes were read as the two velar loci — **does not exist**
(reporting hallucination, retracted in full). The locus relation is **linear**
throughout the corpus, in two regimes for /g/: the front half-line **gp**
(front vowels) and the back half-line **gv** (back vowels).

The locus analysis is substantiated **only** by the delivered package
`ohman75/locus9v_linear_reproducibility/` (extended Öhman corpus, 9 SAMPA
vowels × 3 stops × 9 = **243 VCV per chain, 2 × 243 items**, same protocol as
Öhman-75: JD3, 175/75/175 ms, 50 ms silences):

- `docs/` — the two US-English reports (`Locus_Equations_Linear_2026-12-03.pdf`,
  `Nine_Vowels_Advantages_2026-12-03.pdf`) and their LaTeX sources;
- `data/` — `locus_equations_2x243_points.csv` (primary per-item
  measurements, guarded; 137 frames rejected over 2×243),
  `locus_equations_2x243.json/.csv` (the 60 linear fits: 2 chains × {F2,F3} ×
  3 Δt × 5 groups; the retracted `fits_S` section removed from this copy) and
  the five-vowel reference files (kept only for the before/after comparison);
- `code/` — the full reproduction chain (synthesis of the 243 items per
  chain, post-processing, `locus_equations_2x243.py`, and figure generators
  that recompute and cross-check every coefficient against the JSON before
  drawing);
- `presentation/` — the US-English 243-card library index pages and
  manifests.

**Full delivered data (shipped).** The complete extended-corpus libraries are
in the repository at `ohman75/extended_9v_libraries/{covtl_library,vtl_library}/`
(243 wav + 243 English spectrograms + manifest + US-English index page each);
the package's `code/` paths are repository-relative and regenerate the whole
chain from them. The first-pass 2 × 75 spectrograms of `vtl75_library/spectro/`
and `ohman75_library/spectro/` are the delivered **US-English re-renders**
(replace the original French-axis renders, same names/folders; regenerate with
`code/render_spectro_en_75.py`). Validation, December 3, 2026:
`locus_equations_2x75.py` re-run from the repository's libraries reproduces
the delivered five-vowel reference files exactly (151 points rows, 60 fits,
77 guard rejections); `fig1_le_grid_linear.py` re-verifies all 24 fits of the
nine-vowel JSON (`ALL FITS MATCH JSON: True`).

### 2.5 Figures (`ohman75/figures/`)

`fig4_comparison_en.png` is the page's own *F2 summary* figure, kept as
delivered. `scripts/make_figures_en.py` draws the remaining analysis figures
in English from the data files: S-fits on six representative items (fig5) and
the 75 silence-masked F2 trajectories aligned on the occlusion center (fig7).
The former five-vowel locus figures (fig6/fig8/fig9) are no longer drawn —
locus evidence now comes exclusively from the delivered nine-vowel package
(§ 2.4bis).

---

## 3. Processing flow — campaign v2 (20 sentences)

```
text ─┬─ [A] vtl-pipeline: CMUdict ARPAbet → SAMPA → .seg (fixed intrinsic
      │     durations) → .ges → tract → WAV + MP4        (natural pace, unpadded)
      └─ [B] covtl-pipeline: CMUdict g2p → syllabified engine SAMPA → polar
            (rho, theta) targets + structural coarticulation → 400 Hz .tract
            → WAV + MP4   (tcons 100 / tvoy 80 ms untuned, --expressive prosody)

.wav files ──► F2 LPC tracking (order 12, 16 kHz, 25 ms window, 10 ms hop,
               continuity gates, Savitzky-Golay 9/2; frames under -45 dB of
               the sentence peak removed) ──► campaign_data.json (10 ms traces)
.tract files ──► prosody metrics (F0 sigma in semitones, pitch accents,
               breath pauses) ──► campaign_data.json
everything ──► comparison.html (media in assets/) and
               comparison_embedded.html (all media inlined)
```

Nothing is tuned, equalized or padded in v2: the two natural speaking rates
are compared as they are (total audio 37.0 s vs 71.6 s, mean ratio ×1.96).
The `.tract` dossier is the campaign's articulatory record — the MP4s were
rendered from these files.

---

## 3bis. Processing flow — TIMIT-25 four-modality campaign (25 prompts)

Two flows produced the two added modalities. Both use **external tooling
cloned from GitHub and never vendored**; this repository holds only the
resulting data, pages and reports.

### (a) Simulated EMA flow — tool: `FBerthommier/vtl-patch-ema` (GPL-3.0-or-later, GIPSA-Lab)

```
kept .tract files (400 Hz) ──► vtl-patch-ema (cloned from GitHub): material-point
                               coil tracker (coils glued to the anatomical outlines,
                               max step <= 0.14 cm/frame, zero layer changes;
                               57/57 patch tests on both pipelines)
                  ──► coil-overlay videos (every 4th tract frame = 100 fps,
                       three-pass dot drawing, USC-TIMIT labels, campaign WAVs muxed)
                  ──► TDx tracks: coil T3 x, 100 Hz -> F2 10 ms grid, campaign
                       silence gate (verified identical masks, 50/50 sides),
                       F2-identical smoothing, gaps kept
campaign_data.json (F2) ──► comparison_ema.html / comparison_embedded_ema.html
results ──► timit25/ema_build/ (videos_ema/, ema_tracks/tdx.json, report/)
```

Render-only: the tool never touches the synthesis engines and no audio/video
of the campaign is re-synthesized. The application report (57/57 tests, pixel
QC 49/50, speaker A/B — identical EMA tracks with either JD3 copy, max |Δ| =
0.0000 cm — and the corr(TDx, F2) analysis, mean +0.25 up to +0.84) is
delivered in `timit25/ema_build/report/report.md`.

### (b) Real flow — tool: `FBerthommier/usctimit-articulatory-tools` (MIT)

```
USC-TIMIT corpus, speaker F1, session blocks 001_001 … 001_025
(the same 25 TIMIT prompts, confirmed against the corpus .trans)
──► usctimit-articulatory-tools (cloned from GitHub): block-level inter-session
    realignment BEFORE cutting —
      block 001_005 (reference): SPARC articulatory estimates (WavLM-based
                     inversion, 12 channels @ 50 Hz) + CTW (tslearn) — absorbs
                     +34 frames (+0.68 s), 12-channel mean |r| = 0.76
      blocks 006_010 … 021_025: audio MFCC-DTW (wrapvideo parameters),
                     block-level and plateau-free (worst frozen MRI stretch
                     0.06 s, the level of the SPARC-CTW reference block)
    MRI video warped onto the EMA timeline (measured EMA + its audio native)
──► cut on the EMA timeline: spike-proof gate (100 ms-median RMS, -32 dB),
    validated against the corpus .trans (5/5 sentences, boundaries within
    ±100 ms); inter-sentence silences reduced to 100/150 ms margins
──► composite videos: the six measured coils projected on the mirrored MRI by
    the calibrated plot2irm recipe + head registration, pixel-verified against
    the tool's own composite renderer (all six coils within 1.1 px);
    pixel QC 25/25 videos (6/6 coils on 3 sampled frames each)
──► real F2 (the campaign LPC tracker on the cut audio) + real TDx (the
    measured dorsum x on the exact F2 protocol) ──► comparison_usctimit.html /
    comparison_embedded_usctimit.html
results ──► timit25/usctimit_build/ (videos_usctimit/, audio/,
            ema_tracks/tdx_usctimit.json, segmentation.json, report/)
```

The real edition yields **50.1 s of real speech** (25 sentences, mean 2.01 s)
with real **corr(TDx, F2) = +0.36** mean — and the dorsum **height** (+0.44) /
radial distance (−0.51) punchline. The full campaign report, the
segmentation/CTW QC and the documented projection limits are delivered in
`timit25/usctimit_build/report/report.md`. The USC-TIMIT corpus itself is not
distributed with the tools nor by this repository: only the derived renders of
the 25 processed sentences are kept, per the corpus terms.

### (c) Fourth-frame flow — the TT2-inverted tract replayed through VTL

```
real USC-TIMIT audio (the 25 cut sentences of usctimit_build/audio/)
──► TensorTract2 neural inversion: speech_to_motor(msrs_type='vtl')
    (campaign tt2_inversion_usctimit25) ──► ONE 441 Hz .tract per sentence
    (19 supra-glottal + 11 glottal parameters) ──► kept in timit25/tract/tt2/
──► VTL re-synthesis in the patch-EMA conditions: vocaltractlab-cython
    (VTL 2.4) + JD3 speaker, 44.1 kHz 16-bit PCM, at the tract's TRUE 441 Hz
    frame clock (100 audio samples per tract frame; the engine's default
    110-sample 400.9 Hz clock would stretch it by ×1.10)
──► patch-EMA post-processing, campaign protocols: coil-overlay videos at
    every 4th tract frame = 110 fps, three-pass dots; LPC F2; TDx on the
    shared silence gate + smoothing
──► comparison_usctimit.html fourth panel; results ──► timit25/tt2_build/
    (audio/, videos_tt2vtl/, ema_tracks/tdx_tt2vtl.json, report/)
```

Durations 50.22 s vs 50.15 s real (mean ×1.001); corr(TDx, F2) +0.15 mean;
pixel QC 21/25 strict (4 documented anchor-coincidence cases). The three
non-real panels share the inversion's articulatory estimate, so differences
between them are pure engine differences. The direct TT2-neural comparison
was abandoned as not comparable; only the VTL-replayed tracts are shipped.
The full TT2→VTL pipeline is documented in `docs/tt2_vtl/`
(`tt2_vtl_pipeline_doc.pdf`, US English, with the LaTeX source and figures).
### (d) Sound-comparison flow — TT2 neural synthesis of the three tract sets

```
timit25/tract/{covtl,vtl,tt2} (this repository)
──► tt2-vtl-pipeline, tt2 backend: TractSequence.load (header-rate aware)
    → tract_to_motor_series(441 Hz) → tt2.motor_to_speech (Conformer +
      HiFi-GAN + TitaNet), conditioning voice = each side's physical twin
    (assets/covtl, assets/vtl, tt2_build/audio) → 75 wav 16 kHz
──► F2 (campaign LPC) + TDx (vtl-patch-ema, same side's tract) →
    timit25/tt2_synth/ (synth/tt2_from_{covtl,vtl,tt2}/, audio_real/,
    comparison.html self-contained, campaign_data.json)
```

Tract duration fixes the neural wav duration (covtl ×2.05 / vtl ×1.09 /
tt2 ×0.98 vs the real 50.57 s); the ×1.10 stretch of the 441 Hz tt2 set
(hard-coded sr=400 loader) was detected and corrected. Full details and
checks in `timit25/tt2_synth/README.md`; technical documentation:
`docs/tt2_synth/tt2-synth-timit25-documentation.pdf` (PDF + LaTeX source).

The delivered four-modality self-contained page (118 MB) exceeds GitHub's
100 MB per-file limit as raw HTML and is committed as the ZIP archive
`timit25/comparison_embedded_usctimit_4modality.zip` (84 MB, the same page
inside); the unpacked committed `comparison_embedded_usctimit.html` remains
the three-modality edition.

---

## 4. Data formats

- **`.tract`** — VocalTractLab tract-parameter sequences (400 Hz on the COVTL
  side: 30 parameters per frame; VTL side: native tract-sequence text files at
  2.5 ms frames).
- **`formants/*_F123.csv`** — columns `t_s,F1,F2,F3`; ~10 ms step; `nan`
  marks silence-masked frames.
- **`manifest.json`** — self-describing delivery manifest: campaign, corpus,
  protocol, polar targets, per-item files and metrics (auditable).
- **`comparison75.json`** — per-item records as documented in § 2.4; duration
  values are read from the WAV headers (the manifests store a 2-decimal
  rounding).
- **Media** — WAV 44.1 kHz mono; MP4 H.264 25 fps (720×540 vtl, 960×840
  covtl); PNG spectrograms 300 dpi.

## 5. Roles of the retained scripts

| Script | Role |
|---|---|
| `scripts/ohman75_library.py` | shared library: repository layout, corpus definition (75 items), protocol constants (durations, occlusion centers, guards, flat threshold), manifest/formant loaders, artifact guards, LE protocol helpers, page-banner parser |
| `scripts/comparison75.py` | per-item metrics file (joins manifests + delivered fits; WAV-header durations) |
| `scripts/f2_s_fits_2x75.py` | delivered S-fit summaries of the 150 cases (+ optional documented re-fit) |
| `scripts/make_figures_en.py` | the two remaining English analysis figures (fig5, fig7) |

Campaign v2 synthesis/post-processing (the `vtl-pipeline` / `vtl-synth`
command lines above) is driven by the two pipelines' own CLIs; the campaign's
F2 tracker and page embedder live in the upstream `vtl-vs-covtl-comparisons`
repository (GPL-3.0) and are cited in `NOTICE.md`.
