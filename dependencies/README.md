# Dependencies — external tooling (pinned)

The two tool repositories that produced the **simulated EMA edition** and the
**real USC-TIMIT modality** of the TIMIT-25 campaign. They are attached to
this repository as **git submodules** (not vendored as source copies) and
pinned to the versions used by the campaigns.

| Submodule | Upstream | License | Side |
|---|---|---|---|
| [`vtl-patch-ema/`](vtl-patch-ema/) | https://github.com/FBerthommier/vtl-patch-ema | GPL-3.0-or-later (GIPSA-Lab) | simulation: material-point coil tracking on the kept `.tract` files, 100 fps coil-overlay rendering, TDx protocol, `check_anchor_quality.py` |
| [`usctimit-articulatory-tools/`](usctimit-articulatory-tools/) | https://github.com/FBerthommier/usctimit-articulatory-tools | MIT | real: SPARC/CTW inter-session realignment, block-level video re-timing (audio MFCC-DTW, wrapvideo parameters), calibrated EMA→MRI projection, composite renderer |

Upstream of the real-side tools: the Berkeley Speech-Articulatory-Coding
group — SPARC (Cho et al.) with Microsoft's WavLM-large encoder;
co-registration reference: Kim, Lammert, Ghosh & Narayanan (2014),
*JASA* 135(2), EL115.

## Clone / update the submodules

```bash
git clone --recurse-submodules https://github.com/<owner>/<this-repo>
# or, inside an existing checkout:
git submodule update --init --depth 1 dependencies/vtl-patch-ema dependencies/usctimit-articulatory-tools
```

## The realignment patch

`usctimit_realignment_timit25.patch` is a pure git diff (4 new files,
795 insertions, no modification of upstream code) that adds the TIMIT-25
campaign layer on top of `usctimit-articulatory-tools` at pinned commit
`a0ce7bacd01bd8af4d82c96d3867730197cba31d`:

- `campaigns/timit25/README.md` — campaign overview
- `campaigns/timit25/stage_sentences.py` — sentence staging from the corpus
- `campaigns/timit25/realign_sparc_ctw.py` — SPARC + CTW realignment (block 001_005)
- `campaigns/timit25/realign_mfcc_block_dtw.py` — block-level MFCC-DTW re-timing (blocks 006_010–021_025)

Apply:

```bash
cd dependencies/usctimit-articulatory-tools
git checkout a0ce7bacd01bd8af4d82c96d3867730197cba31d
git apply --check ../../dependencies/usctimit_realignment_timit25.patch   # dry-run
git apply ../../dependencies/usctimit_realignment_timit25.patch
```

The reproduction results of this exact setup (bit-identical ref2tar arrays,
mean |r| = 0.762 on the CTW block, −32 dB segmentation validated against the
corpus `.trans`) are delivered in
[`../docs/timit25_realignment/`](../docs/timit25_realignment/) — see also the
methods report and the realignment annex PDFs there.

## Licensing note

These submodules carry their own licenses (GPL-3.0-or-later and MIT): clone
them, do not expect them to be redistributed inside this repository's own
license terms. This repository's data and pages remain CC BY 4.0 / GPL-3.0 —
see [`../LICENSES.md`](../LICENSES.md) and [`../NOTICE.md`](../NOTICE.md).
