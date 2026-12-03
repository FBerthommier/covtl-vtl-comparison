#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""US-English translation of the EXTENDED library presentation HTML
(extended library — 9 vowels, Öhman extended corpus).

Applies to both mirror chains:
  - extended_9v_libraries/covtl_library/index.html  (covtl-pipeline; French
  originals are generated at the author's site and are not shipped)
  - extended_9v_libraries/vtl_library/index.html    (vtl-pipeline)
and writes index_en.html next to each French original (originals untouched).

Only the fixed French strings are translated (title, header, corpus
description, filter buttons, per-card status); item names, SAMPA vowel
labels, F2 numeric metadata and media paths are language-neutral and are
kept byte-identical so the English page keeps working with the same
relative assets (spectro/, wav/).
"""
from pathlib import Path

LIBS = [
    ("extended_9v_libraries/covtl_library", "covtl-pipeline"),
    ("extended_9v_libraries/vtl_library", "vtl-pipeline"),
]

HEADER_P_FR = (
    "Corpus : extension d'Öhman (1966), JASA 39(1), 151-168 — 9 voyelles SAMPA\n"
    "a e i o u y E O 2 × 3 occlusives × 9 · protocole : Berthommier (2025),\n"
    "Interspeech (arXiv:2505.22455) · locuteur JD3 · V1 175 ms / C 75 ms / V2 175 ms ·\n"
    "vidéos non générées (campagne d'analyse des équations du locus)."
)
HEADER_P_EN = (
    "Corpus: extension of Öhman (1966), JASA 39(1), 151–168 — 9 SAMPA vowels\n"
    "a e i o u y E O 2 × 3 stops × 9 · protocol: Berthommier (2025),\n"
    "Interspeech (arXiv:2505.22455) · speaker JD3 · V1 175 ms / C 75 ms / V2 175 ms ·\n"
    "videos not generated (locus-equation analysis campaign)."
)


def translate(src: Path, chain: str) -> str:
    h = src.read_text(encoding="utf-8")
    assert 'lang="fr"' in h and h.count("<p class=\"statut\">simule</p>") == 243
    h = h.replace('<html lang="fr">', '<html lang="en">', 1)
    h = h.replace(
        f"<title>Bibliothèque Öhman étendu — 9 voyelles ({chain})</title>",
        f"<title>Extended Öhman Library — 9 Vowels ({chain})</title>", 1)
    h = h.replace(
        "Bibliothèque « Öhman étendu — 9 voyelles » — 243 simulations V1CV2\n"
        f"({chain})",
        f"Extended Öhman Library — 9 Vowels — 243 V1CV2 simulations ({chain})", 1)
    h = h.replace(HEADER_P_FR, HEADER_P_EN, 1)
    h = h.replace(">tout (243)<", ">all (243)<", 1)
    h = h.replace('<p class="statut">simule</p>',
                  '<p class="statut">simulated</p>')
    assert 'lang="en"' in h and "simule<" not in h and "tout (243)" not in h
    return h


for lib, chain in LIBS:
    src = Path(lib) / "index.html"
    out = Path(lib) / "index_en.html"
    out.write_text(translate(src, chain), encoding="utf-8")
    n_cards = out.read_text(encoding="utf-8").count('class="carte"')
    print(f"written {out}  ({n_cards} cards, chain={chain})")
