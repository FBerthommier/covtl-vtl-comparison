# NOTICE

Third-party components relied upon by this repository. The two campaign
tool repositories are **attached as pinned git submodules**
([`dependencies/`](dependencies/README.md)) and carry their own licenses;
every other component is not redistributed: this file records what was used
to produce the campaigns, under which terms, and how to cite it.
This repository itself is GPL-3.0-or-later (see [`LICENSE`](LICENSE));
its comparison data is CC BY 4.0 (see [`LICENSES.md`](LICENSES.md)).

## 1. VocalTractLab (2.3 and 2.4)

- Author: Peter Birkholz & the VocalTractLab team, TU Dresden
  (https://vocaltractlab.de).
- Usage: **VTL 2.3** drives the vtl-pipeline side of both campaigns (via
  `libVocalTractLabApi.so`, ctypes); **VTL 2.4** drives the covtl-pipeline
  side (via the `vocaltractlab-cython` binding).
- Provides: the articulatory engine, the geometric glottis model, the C API,
  and the **`JD3.speaker`** reference speaker definition.
- License: GPL-3.0 (see their distribution terms).
- Citation: Birkholz, P. (2017 and follow-ups), VocalTractLab 2.3; *VocalTractLab 2.4 user manual* (2025).

## 2. COVTL / covtl-pipeline

- Author: Frédéric Berthommier (https://github.com/FBerthommier/covtl-pipeline).
- Usage: covtl-synth 1.2.4 / covtl 1.2.6 synthesized the entire COVTL side
  (v2 sentences with `--expressive` prosody; Öhman-75 logatomes with
  `--tvoy 175 --tcons 75`), using the COVTL polar model (rho, theta targets,
  structural coarticulation).
- License: GPL-3.0-or-later.
- Citation of the model: "A mathematical model of the vowel space",
  arXiv:2111.00868; arXiv:2307.02299; JEP 2024; Interspeech 2025
  (hal-05233039); and Berthommier, F. (2025), *Articulatory modeling of the
  S-shaped F2 trajectories observed in Öhman's spectrographic analysis of VCV
  syllables*, Interspeech 2025, arXiv:2505.22455 (the S-curve/locus-equation
  protocol used by the Öhman-75 analysis).

## 3. vtl-pipeline

- Author: Frédéric Berthommier (https://github.com/FBerthommier/vtl-pipeline),
  concentrating the create_vtl_corpus chain of Konstantin Sering
  (Universität Tübingen) and the quantling/krug backends.
- Usage: vtl-pipeline 0.1.0 synthesized the entire VTL side of both campaigns
  (`.seg` → `.ges` → `.tract` → `.wav` → `.mp4`), including the Öhman-75
  mirror library (`vtl75_library`).
- Components it concentrates: create_vtl_corpus (K. Sering; GPL-3.0), the
  bundled VTL 2.3 binary, and the `phone_attributes` table.
- License: GPL-3.0-or-later.
- Citation: Krug, P., Wagner, P., Birkholz, P. & Sering, K. — TensorTract3
  (ESSV 2026); Sering, K., *PAULE* PhD thesis (2023).

## 4. JD3 reference speaker

- Provider: VocalTractLab (`JD3.speaker`).
- Usage: the single voice of every realization in both campaigns; verified
  byte for byte across the four copies in use (SHA-256 `e1e592da…8a503`,
  91,067 bytes).
- Terms: distributed with VocalTractLab (GPL-3.0); the speaker definition
  itself is not redistributed by this repository - download it from
  vocaltractlab.de.

## 5. Other components

- **FBerthommier/vtl-patch-ema** — Frédéric Berthommier, GIPSA-Lab.
  GPL-3.0-or-later. **External tooling, pinned as the git submodule**
  [`dependencies/vtl-patch-ema`](dependencies/README.md) — obtain it from
  https://github.com/FBerthommier/vtl-patch-ema. Used render-only on the
  TIMIT-25 EMA edition: material-point coil tracking (v3.2) on the kept
  `.tract` files, coil-overlay rendering at 100 fps, the TDx protocol and the
  `check_anchor_quality.py` anchor-quality tool.
- **TensorTract2 (TT2)** — Paul Krug, Peter Wagner, Peter Birkholz &
  Konstantin Sering (ESSV 2026, TensorTract2/3; neural engine ICASSP 2025,
  Apache-2.0 + Commons Clause — no resale): the neural articulatory
  inversion (`speech_to_motor(msrs_type='vtl')`) that produced the
  TT2-inverted tract set of the TIMIT-25 fourth frame
  (`timit25/tract/tt2/`), and the **neural synthesizer**
  (`motor_to_speech`: Conformer + HiFi-GAN + TitaNet, WavLM-large
  conditioning) behind the `tt2_synth_timit25` sound-comparison campaign
  (`timit25/tt2_synth/`). The TT2 tracts are re-synthesized with
  VocalTractLab 2.4 + JD3 (see the "fourth frame" flow in `ARCHITECTURE.md`
  § 3bis-c). Integration pipeline:
  [`FBerthommier/tt2-vtl-pipeline`](https://github.com/FBerthommier/tt2-vtl-pipeline)
  (GPL-3.0-or-later). Cite Krug et al., TensorTract2/3 (ESSV 2026).
- **FBerthommier/usctimit-articulatory-tools** — Frédéric Berthommier. MIT.
  **External tooling, pinned as the git submodule**
  [`dependencies/usctimit-articulatory-tools`](dependencies/README.md)
  (commit `a0ce7ba` + the campaign layer
  [`dependencies/usctimit_realignment_timit25.patch`](dependencies/usctimit_realignment_timit25.patch))
  — obtain it from
  https://github.com/FBerthommier/usctimit-articulatory-tools. Used on the
  TIMIT-25 real modality: SPARC/CTW inter-session realignment, block-level
  video re-timing (audio MFCC-DTW, wrapvideo parameters), calibrated EMA→MRI
  projection (historical plot2irm recipe + head registration) and the
  composite renderer. Upstream: SPARC — Cho et al., Berkeley Speech Group
  (Speech-Articulatory-Coding) with Microsoft's WavLM-large encoder;
  co-registration reference: Kim, Lammert, Ghosh & Narayanan (2014),
  *JASA* 135(2), EL115.
- **USC-TIMIT** — Narayanan et al. (2014), *Journal of the Acoustical
  Society of America*, 136(4), 1787–1801, doi:10.1121/1.4894181: the rtMRI +
  EMA corpus of the TIMIT-25 real modality (speaker F1, 25 sentences). The
  corpus is **not distributed** with the tools nor by this repository; only
  the derived renders of the 25 processed sentences are delivered,
  conformingly to the corpus terms.
- **USC-TIMIT sensor naming** (TD/TB/TT/UL/LL/JT) — Byun & Rose, USC Speech
  and Interacting Systems Lab (SAIL), USC-TIMIT EMA corpus naming convention,
  used for the coil labels of the TIMIT-25 editions.
- **TIMIT** (Garofolo, Lamel, Fisher, Fiscus, Pallett, Dahlgren & Zue, 1993;
  Linguistic Data Consortium) — source of the 25 sentence prompts of the
  TIMIT-25 campaign; cite Garofolo et al. (1993) for the prompts.
- **CMU Pronouncing Dictionary** - English g2p data of campaign v2
  (© 1993-2015 Carnegie Mellon University; BSD-2-Clause; python package
  `cmudict` 1.1.3).
- **ffmpeg** - MP4 encoding (covtl: bundled GPL builds via imageio-ffmpeg;
  vtl: system ffmpeg). GPL build.
- **vtl-vs-covtl-comparisons** (F. Berthommier, GPL-3.0) - upstream
  repository of the v1/v2 campaign tooling (F2 tracker `track_f2.py`, page
  embedder `embed_campaign.py`, voicing analysis); cited here because the
  campaign pages were generated with it.
- **Python scientific stack** - numpy/scipy/matplotlib (BSD-3-style
  licenses) for the analysis scripts under `scripts/`.

## 6. Corpus citation conditions

The Öhman-75 corpus mirrors the spectrographic measurements of:

> Öhman, S. E. G. (1966). Coarticulation in VCV utterances: spectrographic
> measurements. *Journal of the Acoustical Society of America*, 39(1),
> 151-168.

Scientific reuse of the corpus (data) must cite this paper together with the
repository citation given in [`LICENSES.md`](LICENSES.md). The original
Öhman figures are scheduled for digitization under
`ohman75/*_library/originals/` (pending); until then the
`superposition/` slots remain empty, and nothing in this repository
redistributes copyrighted journal figures.

The real modality of the TIMIT-25 campaign derives from the USC-TIMIT corpus:

> Narayanan, S., et al. (2014). Multimodal corpora development for speech
> science and technology research: the USC-TIMIT corpus. *Journal of the
> Acoustical Society of America*, 136(4), 1787-1801.
> doi:10.1121/1.4894181

Any scientific use of the real modality must cite this corpus paper (and
Garofolo et al. 1993 for the TIMIT prompts). The corpus is not distributed
with the tools nor by this repository: only the derived renders of the 25
processed sentences are delivered, conformingly to the corpus terms.
