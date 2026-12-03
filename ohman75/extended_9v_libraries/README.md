# Extended Öhman libraries — 9 vowels (full delivered data)

Delivered bundle `ohman75_9v_extended_EN` (December 3, 2026): the two
complete synthesis libraries of the extended nine-vowel corpus
(2 × 243 VCV items, wav + English spectrograms + manifest + US-English
index page each), renamed to the repository's English folder convention.
Reproduced end-to-end by `locus9v_linear_reproducibility/code/`.

# Ohman-75 Extended Library — US-English Presentation Bundle

This bundle packages the two extended 9-vowel synthesis libraries together with
their US-English presentations (`index.html`), the 486 English-re-rendered
spectrograms, the synthesized WAV audio, and — in a separate folder — the
US-English translation of the spectrograms that were in French in the first
Ohman-75 pass.

## Contents

| Path | Content |
|------|---------|
| `covtl_library/` | covtl-pipeline library — 243 V1CV2 items (9 SAMPA vowels `a e i o u y E O 2` × `/b/ /d/ /g/` × 9), speaker JD3, tvoy 175 ms / tcons 75 ms |
| `vtl_library/` | VTL (VocalTractLab 2.3) mirror library — the same 243 items re-synthesized under identical conditions, for the VTL vs covtl comparison |
| `first_pass_75_FR_to_EN/` | US-English re-renders of the FIRST-PASS Ohman-75 spectrograms (5-vowel libraries, 75 items each) that were originally rendered in French |
| `code/` | Rendering scripts (`render_spectro_en_9v.py`, `render_spectro_en_75.py`) that regenerate every English spectrogram from the WAV files |

Each library folder (`covtl_library/`, `vtl_library/`) contains:

- `index.html` — the US-English presentation. Open it in any browser: consonant
  filters (`/b/`, `/d/`, `/g/`), one card per item with F2 onset→target values,
  the English spectrogram and an audio player.
- `spectro_en/` — 243 per-item spectrograms with F1–F3 LPC tracks, English
  labels: "time (s)", "frequency (Hz)", "spectrogram + F1–F3 (LPC)".
- `wav/` — 243 synthesized WAV files (44.1 kHz), so the audio players of
  `index.html` work offline.
- `manifest.json` — provenance / audit manifest of the campaign.

## Rendering rule (spectro_en vs spectro)

The English figures are re-renders, not edits: the WAV waveform, the LPC
formant analysis (16 kHz, 25 ms / 10 ms) and every plotting parameter
(figsize, dpi, specgram NFFT 1024 / noverlap 896 / gray_r, colors, limits)
are strictly identical to the original French rendering — only the label
language changes. The French originals remain untouched in the source
libraries (`spectro/`), which is why this bundle ships `spectro_en/`.

## First-pass folder

`first_pass_75_FR_to_EN/` holds the translation of the spectrograms that were
in French in the first Ohman-75 pass — see its own `README.md` for details
(75 covtl + 75 VTL = 150 PNGs).
