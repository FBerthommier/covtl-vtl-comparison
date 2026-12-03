# Reproducibility Package — Linear Locus Equations for the Extended Öhman Corpus (9 Vowels)

Version 2026-12-03 — mirror-synthesis campaign team
This package gathers every document needed to reproduce the corrected linear
locus-equation analysis of the extended "Öhman — 9 vowels" corpus (2 chains ×
243 VCV items) and the two US-English reports that present it.

## Campaign conditions (identical on both chains)

- Corpus: extension of Öhman (1966), JASA 39(1), 151–168 — 9 SAMPA vowels
  (a e i o u y E O 2) × 3 stops (/b/ /d/ /g/) × 9 = 243 V1CV2 items per chain.
- Speaker JD3; durations V1 175 ms, closure 75 ms, V2 175 ms; 50 ms flanking
  silences.
- Two mirror chains driven by the same speaker file: covtl-pipeline
  (vtl-synth / covtl-synth 1.2.4, VocalTractLab 2.4 backend) and vtl-pipeline
  (VocalTractLab 2.3, symbolic gestural scores .seg → .ges → .tract → .wav).
- Formant measurement: LPC at 16 kHz (25 ms window, 10 ms step); vowel
  targets are stable-window medians; consonantal frames are sampled at
  Δt = ±40 ms from the closure center (12 ms tolerance) and the center value
  is linearly interpolated; double anti-artifact guard (measured-side band
  and V1/V2 anchor corridors); 137 guarded frames rejected over 2×243.

## Contents

- `docs/` — final reports and their sources
  - `Locus_Equations_Linear_2026-12-03.pdf` — US-English methodology summary;
    linear locus equations only; /g/ modeled by TWO HALF-LINES (gp front, gv
    back); Figure 1 corrected so the two /g/ half-lines appear in all panels.
  - `Nine_Vowels_Advantages_2026-12-03.pdf` — analysis of the advantages of
    extending the vowel inventory from five to nine vowels.
  - `docs/latex/` — LaTeX sources (main_linear.tex, main_vowels.tex), the
    two HTML cover pages, and the three figures (fig1_le_grid.png,
    fig2_coverage.png, fig3_gp_gain.png).
- `data/` — measured and fitted results
  - `locus_equations_2x243_points.csv` — per-item measurements (F2/F3
    targets, consonantal frames, guards) — the primary data of the report.
  - `locus_equations_2x243.json` — fitted linear coefficients (60 fits:
    2 chains × {F2, F3} × 3 Δt × 5 groups). The retracted S-shaped fits
    (`fits_S`) have been REMOVED from this copy (see "Retraction").
  - `locus_equations_2x243.csv` — same fits in tabular form.
  - `locus_equations_2x75_points.csv`, `locus_equations_2x75.json`,
    `locus_equations_2x75.csv` — five-vowel reference corpus used for the
    before/after comparison in the vowels report.
- `code/` — the full reproduction chain, in order
  1. `campaign_run_9v.py` — covtl synthesis of the 243 items (vtl-synth,
     `--tvoy 175 --tcons 75`, no video).
  2. `mirror_run_9v.py` — VTL mirror synthesis of the same 243 items.
  3. `campaign_postprocess_9v.py` — libraries, LPC extraction
     (spectrograms, formants CSV), manifests and US-English index.html.
     Paths are repository-relative: the two 9-vowel libraries live in
     `ohman75/extended_9v_libraries/{covtl_library,vtl_library}/`.
  4. `locus_equations_2x243.py` — locus-equation computation (produces the
     points CSV and the JSON).
  5. `fig1_le_grid_linear.py` — CORRECTED Figure 1 generator: recomputes the
     fits from the points CSV, cross-checks them against the JSON, and draws
     the six panels with the /b/, /d/ lines AND the two /g/ half-lines
     (gp/gv) with their points and locus diamonds.
  6. `fig23_vowels_pdf.py` — generators for Figures 2 and 3 of the vowels
     report (coverage and gp identifiability), recomputed from the points
     CSVs.
  7. `translate_library_9v_en.py` — US-English translation of the library
     presentation HTML (the French match patterns target the author-site
     French originals, which are not shipped).
  8. `render_spectro_en_9v.py` — English re-render of the 243 spectrograms
     per library (axis labels "time (s)" / "frequency (Hz)") into
     `spectro_en/`.
  - `locus_equations_2x75.py` — five-vowel analysis (historical, for the
     comparison data above); paths point at the repository's first-pass
     libraries `ohman75/ohman75_library/` and `ohman75/vtl75_library/`.
  - `render_spectro_en_75.py` — English re-render of the 2 × 75 first-pass
     spectrograms, written in place into each library's `spectro/` folder
     (the folder the comparison pages point to). Content-identical to the
     delivered PNGs (same extraction and plotting parameters); PNG bytes
     themselves are not deterministic across matplotlib builds.
- `presentation/` — US-English library presentations
  - `bibliotheque_ohman9v_index_en.html` — covtl-pipeline, 243 cards
    (audio + spectrogram per item).
  - `bibliotheque_vtl9v_index_en.html` — vtl-pipeline, same.
  - `manifest_ohman9v_covtl.json`, `manifest_vtl9v.json` — library
    manifests (conditions, commands, polar targets; translated to US
    English, keys aligned with the repository's `*_library` manifests).

## Retraction (important)

An earlier reporting stage claimed an S-shaped (sigmoidal) locus equation for
the pooled /g/, whose asymptotes were read as the two velar loci. **That
equation does not exist — it was a hallucination and is retracted in full.**
The locus relation is LINEAR throughout this corpus, in two regimes for /g/:
the front half-line gp (front vowels i, e, E, y, 2) and the back half-line gv
(back vowels a, O, o, u). Accordingly, the `fits_S` section has been removed
from the JSON copy in this package; no S-curve file is included. The
`fit_LE_S` function still present in `locus_equations_2x243.py` is kept
only as the archived code that produced the historical (now retracted)
outputs; its results must not be cited.

## How to reproduce

Run the scripts of `code/` in the numbered order above (each header documents
its usage and the exact synthesis commands). Figures and coefficients are
fully determined by `data/locus_equations_2x243_points.csv`: `fig1` and
`fig23` recompute and verify every fitted coefficient against the JSON before
drawing. Reports are compiled from `docs/latex/` (e.g. `pdflatex
main_linear.tex`).

**The heavy media assets ARE shipped in this repository**, at
`ohman75/extended_9v_libraries/{covtl_library,vtl_library}/`
(243 wav + 243 English spectrograms + manifest + index page each) — so the
whole chain, from the delivered audio to the locus fits, can be checked
without re-synthesizing. `locus_equations_2x75.py` was re-run from the
repository's first-pass libraries as a validation: it reproduces the
delivered five-vowel reference files exactly (151 points rows, 60 fits,
77 guard rejections — all identical).
