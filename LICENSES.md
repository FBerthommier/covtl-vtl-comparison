# Licenses

Quick reference of what is licensed how. For third-party components see
[`NOTICE.md`](NOTICE.md).

| Scope | License | Where |
|---|---|---|
| Repository **code and documentation** (analysis scripts under `scripts/`, markdown documentation, LaTeX report, comparison pages as documents) | [GPL-3.0-or-later](LICENSE) | `LICENSE` |
| Comparison **data** — audio (`.wav`), videos (`.mp4`), tract files (`.tract`, `.seg`, `.ges`), spectrograms (`.png`), formant trajectories (`formants/*.csv`), manifests (`manifest.json`, `campaign_data.json`), analysis files (`ohman75/data/*`, `ohman75/figures/*`), and the media embedded in the HTML pages | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) | this file — **with the USC-TIMIT special notice below** |
| External tooling pinned as git submodules under [`dependencies/`](dependencies/README.md) — [`FBerthommier/vtl-patch-ema`](https://github.com/FBerthommier/vtl-patch-ema) (GPL-3.0-or-later, EMA simulation side) and [`FBerthommier/usctimit-articulatory-tools`](https://github.com/FBerthommier/usctimit-articulatory-tools) (MIT, USC-TIMIT real side) — carry their **own** licenses, not covered by this repository's terms | GPL-3.0-or-later / MIT (their own terms) | [`NOTICE.md`](NOTICE.md) |

## Code and documentation - GPL-3.0-or-later

Copyright (C) 2026 Frédéric Berthommier — COVTL project, GIPSA-Lab.

This repository's code, scripts and documentation are free software: you can
redistribute and/or modify them under the terms of the GNU General Public
License as published by the Free Software Foundation — either version 3 of
the License or (at your option) any later version, with no warranty (see
[`LICENSE`](LICENSE) for the full terms).

## Data - CC BY 4.0

The comparison corpora produced by the campaigns are released under the
Creative Commons Attribution 4.0 International license. You are free to
share and adapt the data for any purpose, provided that you:

1. **Give appropriate credit**, using the citation format below;
2. **Provide a link to the license** (https://creativecommons.org/licenses/by/4.0/);
3. **Indicate if changes were made** to the data.

Suggested citation:

> Berthommier, F. (2026). *VTL-pipeline vs COVTL-pipeline - English synthesis
> comparison repository: v2 natural-prosody campaign, Öhman-75 mirror
> comparison with F2 trace, and TIMIT-25 three-modality comparison (incl.
> real USC-TIMIT renders)* (November-December 2026). CC BY 4.0.

### USC-TIMIT special notice (derived real renders)

The real-speaker renders of the TIMIT-25 campaign
(`timit25/usctimit_build/` and the real-panel media of the ternary page) are
**derived from the USC-TIMIT corpus** — Narayanan et al. (2014), *JASA*
136(4), 1787-1801, doi:10.1121/1.4894181.

- The corpus itself is **not distributed** with the tools nor by this
  repository: only the derived renders of the 25 processed sentences are
  kept, within the limits of the corpus terms.
- Any scientific use of the real modality **must cite the corpus paper**
  (see [`NOTICE.md`](NOTICE.md) § 6) together with this repository's citation.
- Where the corpus terms impose stricter conditions than CC BY 4.0 on the
  source material, those conditions **prevail** for the derived renders.

### Academic citation of the underlying corpora

Any scientific use of the Öhman-75 corpus must cite the original
spectrographic measurements it mirrors:

> Öhman, S. E. G. (1966). Coarticulation in VCV utterances: spectrographic
> measurements. *Journal of the Acoustical Society of America*, 39(1),
> 151-168.

and the protocol reference:

> Berthommier, F. (2025). Articulatory modeling of the S-shaped F2
> trajectories observed in Öhman's spectrographic analysis of VCV syllables.
> *Proceedings of Interspeech 2025*, arXiv:2505.22455.

Additional vowel-system context (key positions of the vowel system) may cite:

> Schwartz, J.-L., Boë, L.-J., Vallée, N., Abry, C. (2012). The dispersion-focalization theory of vowel percepts. *Journal of Phonetics*, 40, 20-36.

### Engine and speaker attribution (data provenance)

The data was synthesized with third-party GPL-3.0 software whose terms apply
to those tools (see [`NOTICE.md`](NOTICE.md)); the **audio and derived files
produced by running them** are what this repository distributes under
CC BY 4.0. Attribution of the synthesis chain and of the JD3 reference
speaker (VocalTractLab, P. Birkholz et al.) must be preserved in derivative
works - the credits block of `README.md` is the reference wording.
