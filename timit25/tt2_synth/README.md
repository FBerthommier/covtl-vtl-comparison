# TT2 neural synthesis of the three TIMIT-25 tract sets — campaign `tt2_synth_timit25`

**25 TIMIT sentences × 3 tract sets = 75 TensorTract2 neural syntheses**, plus
the **real USC-TIMIT F1** recording as the reference, a self-contained HTML
comparison page and the campaign data.

The three tract sets come from this repository's TIMIT-25 campaign
([`FBerthommier/covtl-vtl-comparison`](https://github.com/FBerthommier/covtl-vtl-comparison)):

| set | source in the repository | format | rate |
|---|---|---|---|
| **COVTL** | `timit25/tract/covtl/` | covtl `.tract` (30 values/line) | 400 Hz |
| **VTL** | `timit25/tract/vtl/` | native VTL `*_tract_sequence.txt` (alternating glottis+tract) | ~400.9 Hz (110 samples @ 44.1 kHz) |
| **TT2** | `timit25/tract/tt2/` | covtl `.tract` (TT2 inversion of the real audio) | **441 Hz** |

Each tract is synthesized by the **neural engine** TensorTract2 of the
[`FBerthommier/tt2-vtl-pipeline`](https://github.com/FBerthommier/tt2-vtl-pipeline)
pipeline (`tt2` backend, `motor_to_speech`: Conformer + HiFi-GAN + TitaNet,
16 kHz output), with the **physical twin of the same tract** from this
repository (`assets/covtl/`, `assets/vtl/`, `tt2_build/audio/`) as the
**conditioning voice**, for a constant voice identity per side.

## 1. Contents

| path | content |
|---|---|
| `synth/tt2_from_covtl/` | 25 wav — TT2 neural synthesis of the **COVTL** tracts (16 kHz) |
| `synth/tt2_from_vtl/` | 25 wav — TT2 neural synthesis of the **VTL** tracts (16 kHz) |
| `synth/tt2_from_tt2/` | 25 wav — TT2 neural synthesis of the **TT2-inversion** tracts (16 kHz) |
| `audio_real/` | 25 wav — real USC-TIMIT F1 recordings (reference, 22 050 Hz, TIMIT-25 cuts with reduced silences) |
| `comparison.html` | **self-contained** comparison page (~12 MB): 25 cards × 4 panels, 100 wav inlined as data-URIs, F2 and TDx tracks drawn in canvas |
| `campaign_data.json` | all campaign data: durations, F2 tracks (Hz, 10 ms grid), TDx (cm), corr(TDx,F2), protocols |
| `README.md` | this document |

The input `.tract` files are byte-for-byte copies of this repository's
`timit25/tract/` dossier and are not duplicated here.

## 2. The process, step by step

### 2.1 Environment setup

```bash
git clone https://github.com/FBerthommier/tt2-vtl-pipeline
cd tt2-vtl-pipeline
pip install -r requirements.txt                     # torch CPU, transformers, etc.
pip install -e third_party/tensortract2 --no-deps    # TT2 neural engine
pip install -e third_party/vtl-pipeline             # for vtl-patch-ema (TDx tracks)
python scripts/download_tt2_weights.py              # 188 MB checkpoint (SHA-256 checked)
```

The `tensortract2` module loads WavLM-large (`microsoft/wavlm-large`, 1.26 GB)
through `transformers`; offline, the local folder can be substituted
(`from_pretrained` redirection patch).

### 2.2 Neural synthesis of the 75 tracts

For each sentence and each side (the pipeline's `tt2` backend chain):

```
.tract  →  TractSequence.load()            (format AND real rate auto-detected)
        →  tract_to_motor_series(resample_to=441)   (VTL MotorSeries 441 Hz)
        →  tt2.motor_to_speech(msrs, target=<voice>) (Conformer + HiFi-GAN + TitaNet)
        →  16 kHz 16-bit PCM wav
```

The conditioning voice is the physical twin of the same tract:
`assets/covtl/<id>.wav`, `assets/vtl/<id>.wav`, `tt2_build/audio/<id>.wav`
(the repository's physical VTL/COVTL wav, produced from the same `.tract`).

Campaign script: `python scripts/synth25.py` (75 syntheses ≈ 84 s CPU).

**Important implementation note**: the pipeline's `TractSequence.load()`
hard-codes `sr=400` for the covtl format, while the TT2-set `.tract` files
declare `# sample_rate: 441` in their header. Without correction the wavs
come out stretched by ×1.10 (a pitfall documented in this repository's README
for the VTL re-synthesis). The loader was patched to honor the
`# sample_rate:` header — the verified durations then match the tract
(synthesis/tract ratio: covtl ×0.997 · vtl ×0.995 · tt2 ×0.990).

### 2.3 F2 and TDx tracks

- **F2**: LPC tracking on each wav (repository protocol: 16 kHz, 25 ms Hamming
  window, 10 ms step, order 12, roots with bandwidth ≤ 600 Hz, F1/F2 pairing +
  continuity ≤ 500 Hz, 5-frame median, 600 Hz deviation gate, gaps ≤ 30 ms
  filled, Savitzky-Golay 9/2, silence gate at −45 dB rel. peak, 0.97
  pre-emphasis). **Gaps = silent periods**.
- **TDx**: coil T3 (tongue dorsum) x in cm, the `vtl-patch-ema` material-point
  tracker on the **same side's tract**, every 4th frame interpolated onto the
  F2 10 ms grid, same silence gate; corr(TDx, F2) = Pearson r over the frames
  where both are defined. The **real** side has no tract (the measured
  USC-TIMIT EMA stays in this repository's `usctimit_build/`) — F2 panel only.

### 2.4 The `comparison.html` page

Same structure as this repository's pages (per-sentence cards, blocks of 5):
4 panels per sentence — **real** (green, reference), **TT2←covtl** (blue),
**TT2←vtl** (orange), **TT2←tt2** (purple) — each with its audio player, its
F2 track and its TDx track (except the real), a summary table (durations,
ratios, corr(TDx,F2)) and captions. **100 % self-contained** page: open the
file directly in a browser, no external dependency (wav inlined in base64,
~12 MB).

## 3. Results (25 sentences)

| side | total | ratio vs real | mean corr(TDx,F2) | mean voiced F2 |
|---|---|---|---|---|
| real USC-TIMIT F1 | 50.57 s | — | — | 54 % |
| TT2 ← covtl (400 Hz) | 103.60 s | ×2.05 | +0.13 | 90 % |
| TT2 ← vtl (~400.9 Hz) | 55.24 s | ×1.09 | +0.07 | 61 % |
| TT2 ← tt2 (441 Hz) | 49.74 s | ×0.98 | +0.04 | 52 % |

Reading: **the tract duration fixes the neural wav duration** — the covtl
side already ran at ×2.05 in this repository (the COVTL engine speaks slower,
unconstrained natural tempo), the vtl side ×1.09, the tt2 side ×0.98
(inversion of the real audio). The neural engine renders each tract at its
true length; the tempo differences between the three sides come from their
respective front-ends, not from the TT2 engine. The voice is constant per
side (conditioned on the physical twin of the same tract); the low
corr(TDx,F2) values reflect the large articulatory freedom of the COVTL/VTL
tracts (structural coarticulation) against F2 — the same order of magnitude
as this repository's campaigns.

Per-sentence durations (real → covtl / vtl / tt2):

| # | sentence | real s | covtl s | vtl s | tt2 s |
|---|---|---|---|---|---|
| 001 | this_was_easy_for_us | 1.258 | 2.580 | 1.600 | 1.220 |
| 002 | jane_may_earn_more_money_by_working_hard | 2.255 | 4.920 | 2.520 | 2.220 |
| 003 | she_is_thinner_than_i_am | 1.517 | 3.080 | 1.540 | 1.480 |
| 004 | bright_sunshine_shimmers_on_the_ocean | 2.196 | 4.540 | 2.360 | 2.160 |
| 005 | nothing_is_as_offensive_as_innocence | 2.146 | 4.400 | 2.420 | 2.120 |
| 006 | why_yell_or_worry_over_silly_items | 2.276 | 4.600 | 2.400 | 2.240 |
| 007 | where_were_you_while_we_were_away | 1.716 | 3.660 | 1.920 | 1.680 |
| 008 | are_your_grades_higher_or_lower_than_nancy_s | 2.674 | 5.400 | 2.800 | 2.640 |
| 009 | he_will_allow_a_rare_lie | 1.677 | 3.180 | 1.540 | 1.640 |
| 010 | will_robin_wear_a_yellow_lily | 1.866 | 3.740 | 1.880 | 1.840 |
| 011 | swing_your_arm_as_high_as_you_can | 1.856 | 4.060 | 2.160 | 1.820 |
| 012 | before_thursday_s_exam_review_every_formula | 2.764 | 5.840 | 3.400 | 2.720 |
| 013 | the_museum_hires_musicians_every_evening | 2.485 | 5.440 | 3.340 | 2.460 |
| 014 | a_roll_of_wire_lay_near_the_wall | 1.916 | 3.940 | 2.000 | 1.880 |
| 015 | carl_lives_in_a_lively_home | 1.776 | 3.680 | 1.860 | 1.740 |
| 016 | alimony_harms_a_divorced_man_s_wealth | 2.435 | 4.720 | 2.580 | 2.400 |
| 017 | she_wore_warm_fleecy_woolen_overalls | 2.225 | 4.420 | 2.560 | 2.200 |
| 018 | alfalfa_is_healthy_for_you | 1.736 | 3.420 | 1.980 | 1.700 |
| 019 | when_all_else_fails_use_force | 1.886 | 3.500 | 2.080 | 1.860 |
| 020 | although_always_alone_we_survive | 2.086 | 3.820 | 2.200 | 2.060 |
| 021 | only_lawyers_love_millionaires | 1.787 | 3.820 | 2.060 | 1.760 |
| 022 | did_dad_do_academic_bidding | 1.876 | 3.600 | 1.580 | 1.840 |
| 023 | help_greg_to_pick_a_peck_of_potatoes | 2.116 | 4.620 | 2.160 | 2.080 |
| 024 | a_good_attitude_is_unbeatable | 1.806 | 3.600 | 1.760 | 1.780 |
| 025 | coconut_cream_pie_makes_a_nice_dessert | 2.236 | 5.020 | 2.540 | 2.200 |

*(file names identical in `synth/<side>/`, `audio_real/` and the
repository's `timit25/tract/<set>/` — extension `.wav` / `.tract` /
`_tract_sequence.txt`.)*

## 4. Reproduction

```bash
# one sentence, one side (the pipeline also exposes run-tract as a CLI):
tt2-vtl-pipeline run-tract tract/covtl/001_this_was_easy_for_us.tract \
    --output-dir out/001 --backends tt2 --voice assets/covtl/001_this_was_easy_for_us.wav
```

Complete reproduction chain (what was executed):

```
covtl-vtl-comparison/timit25 (this repository)
  ├─ tract/covtl ──(TractSequence.load 400 Hz → MotorSeries 441 Hz →
  │                 motor_to_speech, voice=assets/covtl)──→ synth/tt2_from_covtl/  [SHIPPED]
  ├─ tract/vtl  ──(native 400.9 Hz format → same, voice=assets/vtl)──→ synth/tt2_from_vtl/  [SHIPPED]
  └─ tract/tt2  ──(covtl 441 Hz format → same, voice=tt2_build/audio)──→ synth/tt2_from_tt2/  [SHIPPED]
USC-TIMIT F1 (real audio, reduced-silence cuts) ──→ audio_real/  [SHIPPED]
F2 (LPC 16 kHz/25 ms/10 ms/order 12/≤600 Hz/±500 Hz/med.5/SG9-2/−45 dB gate)
   + TDx (coil T3, vtl-patch-ema, same side's tract) + corr → comparison.html
   + campaign_data.json  [SHIPPED]
```

## 5. Checks performed

- **75 wav**: durations consistent with the tracts (ratios 0.985–1.000),
  non-silent audio content verified (peaks 0.14–0.89, ≥ 50 % active frames).
- **The ×1.10 stretch of the tt2 set was detected and corrected** (hard-coded
  `sr=400` loader → honoring the `# sample_rate: 441` header), full
  re-synthesis of the `tt2_from_tt2` side (49.74 s ≈ tract duration 50.0 s).
- **HTML page** verified in a headless browser: 25 cards, 100 decodable
  audios, **175/175 canvases painted** (an `F2DATA.traces[n]` access defect
  was found and fixed), no horizontal overflow at 375 px (the table scrolls
  inside its container), 0 console errors; screenshot checked (all 4 track
  colors present).

## 6. Licenses / credits

Tracts, physical wavs and protocols: the `covtl-vtl-comparison` repository
(F. Berthommier, GPL-3.0-or-later) — USC-TIMIT: Narayanan et al. (2014), JASA
136(4); TIMIT: Garofolo et al. (1993), LDC. TensorTract2 neural engine:
Krug et al., ICASSP 2025 (Apache-2.0 + Commons Clause — no resale);
checkpoint `tensortract2_version_uc81_am100.pth` downloaded from the official
mirror (SHA-256 verified), WavLM-large (microsoft, MIT-like) via mirror.
Integration pipeline: `tt2-vtl-pipeline` (GPL-3.0-or-later). TDx tracks:
`vtl-patch-ema` (GIPSA-Lab). Generated December 3, 2026.

## 7. Documentation

The full technical documentation of this campaign is delivered in this
repository at
[`docs/tt2_synth/tt2-synth-timit25-documentation.pdf`](../../docs/tt2_synth/tt2-synth-timit25-documentation.pdf)
(US English, 10 pages) with its LaTeX source (`main.tex`, `tab_rows.tex`,
`figures/`) — the source compiles with pdflatex; the delivered PDF is the
authoritative version.
